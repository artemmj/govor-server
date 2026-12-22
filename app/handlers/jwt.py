import datetime
import uuid
from dataclasses import dataclass

import jwt
from fastapi import HTTPException, status

from app.settings import settings


@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str
    session_id: uuid.UUID


class JwtTokenHandler:
    """Утилитарный класс для работы с JWT."""

    def __init__(self):
        self.ALGORITHM = "HS512"
        self.secret = settings.secret_key.get_secret_value()

    async def _decode(self, token: str) -> dict:
        try:
            return jwt.decode(token, self.secret, algorithms=[self.ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Токен истек.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный токен.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    async def encode_jwt_tokens(
        self, user_id: uuid.UUID, session_id: uuid.UUID
    ) -> TokenPair:
        """Создаёт пару access + refresh токенов с общим session_id."""
        now = datetime.datetime.now(datetime.timezone.utc)

        access_payload = {
            "sub": str(user_id),
            "sid": str(session_id),
            "iat": now,
            "exp": now + datetime.timedelta(seconds=settings.access_token_expire),
            "type": "access",
        }
        refresh_payload = {
            "sub": str(user_id),
            "sid": str(session_id),
            "iat": now,
            "exp": now + datetime.timedelta(seconds=settings.refresh_token_expire),
            "type": "refresh",
        }

        return TokenPair(
            access_token=jwt.encode(access_payload, self.secret, self.ALGORITHM),
            refresh_token=jwt.encode(refresh_payload, self.secret, self.ALGORITHM),
            session_id=session_id,
        )

    async def decode_access_token(self, token: str) -> dict:
        """Декодирует access-токен. Проверяет тип."""
        payload = await self._decode(token)
        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Ожидается access-токен.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return payload

    async def decode_refresh_token(self, token: str) -> dict:
        """Декодирует refresh-токен. Проверяет тип."""
        payload = await self._decode(token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Ожидается refresh-токен.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return payload
