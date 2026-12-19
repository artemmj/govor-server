import uuid

from fastapi import status
from fastapi.exceptions import HTTPException

from app.dependencies.db import SessionDep
from app.dao.users import UsersDAO
from app.handlers.jwt import JwtTokenHandler, TokenPair
from app.handlers.password_hash import PasswordHashHandler
from app.schemas.auth import LoginRequestSchema, RefreshRequestSchema


class AuthService:
    def __init__(self, session: SessionDep) -> TokenPair:
        self._users_dao = UsersDAO(session)
        self._password_hash_handler = PasswordHashHandler()
        self._jwt_handler = JwtTokenHandler()

    async def login(self, creds: LoginRequestSchema) -> TokenPair:
        user = await self._users_dao.get_by_phone(creds.phone)
        if not user or not self._password_hash_handler.verify_password(
            creds.password, user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Не удалось залогиниться.",
            )
        # TODO: save to redis
        # await self._session_store.save(
        #     key=f"session:{token_pair.session_id}",
        #     value={"user_id": str(user.id)},
        #     ttl=settings.refresh_token_expire,
        # )
        return self._jwt_handler.encode_jwt_tokens(user.id)

    async def refresh(self, payload: RefreshRequestSchema):
        decoded = await self._jwt_handler.decode_refresh_token(payload.refresh_token)

        # session_id = uuid.uuid4()
        # # Проверяем, что сессия не отозвана
        # if not await self._session_store.exists(f"session:{session_id}"):
        #     raise HTTPException(status_code=401, detail="Сессия недействительна")

        user_id = uuid.UUID(decoded.get("sub"))
        return self._jwt_handler.encode_jwt_tokens(user_id)
