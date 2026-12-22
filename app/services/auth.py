import hashlib
import uuid

from fastapi import status
from fastapi.exceptions import HTTPException

from app.dependencies.db import DbSessionDep
from app.dependencies.redis import RedisDep
from app.dao.users import UsersDAO
from app.handlers.jwt import JwtTokenHandler, TokenPair
from app.handlers.password_hash import PasswordHashHandler
from app.schemas.auth import LoginRequestSchema, RefreshRequestSchema
from app.services.session_store import SessionStore
from app.settings import settings


class AuthService:
    def __init__(self, session: DbSessionDep, redis: RedisDep):
        self._users_dao = UsersDAO(session)
        self._password_hash_handler = PasswordHashHandler()
        self._jwt_handler = JwtTokenHandler()
        self._session_store = SessionStore(redis)

    async def login(self, creds: LoginRequestSchema) -> TokenPair:
        user = await self._users_dao.get_by_phone(creds.phone)
        if not user or not self._password_hash_handler.verify_password(
            creds.password, user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Не удалось залогиниться.",
            )

        if not user.is_active or user.is_banned:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Пользователь неактивен или заблокирован.",
            )

        sess_id = uuid.uuid4()
        tokens_pair = await self._jwt_handler.encode_jwt_tokens(user.id, sess_id)
        await self._session_store.save(
            session_id=sess_id,
            user_id=str(user.id),
            refresh_token=tokens_pair.refresh_token,
            ttl=settings.refresh_token_expire,
        )
        return tokens_pair

    async def refresh(self, payload: RefreshRequestSchema):
        decoded = await self._jwt_handler.decode_refresh_token(payload.refresh_token)
        sess_id = decoded.get("sid")

        if not await self._session_store.exists(sess_id):
            raise HTTPException(status_code=401, detail="Сессия недействительна.")

        try:
            token_user_id = uuid.UUID(decoded.get("sub"))
        except ValueError:
            raise HTTPException(
                status_code=401, detail="Ошибка при декодировании токена."
            )

        sess_user_id = await self._session_store.get_user_id(sess_id)
        if sess_user_id is None or sess_user_id != str(token_user_id):
            raise HTTPException(status_code=401, detail="Некорректный токен.")

        refresh_hash = await self._session_store.get_refresh_hash(sess_id)
        if refresh_hash != hashlib.sha256(payload.refresh_token.encode()).hexdigest():
            raise HTTPException(status_code=401, detail="Некорректный токен.")

        tokens_pair = await self._jwt_handler.encode_jwt_tokens(token_user_id, sess_id)
        await self._session_store.save(
            session_id=sess_id,
            user_id=sess_user_id,
            refresh_token=tokens_pair.refresh_token,
            ttl=settings.refresh_token_expire,
        )
        return tokens_pair

    async def logout(self, user_id: str, session_id: str) -> None:
        await self._session_store.revoke(session_id)
