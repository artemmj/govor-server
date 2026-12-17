import datetime
import uuid
from typing import Tuple

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import HTTPException, status

from app.settings import settings


class PasswordHashHandler:
    """Утилитарный класс для работы с хешированием паролей."""

    def __init__(self):
        self.ph = PasswordHasher(
            time_cost=2, memory_cost=32768, parallelism=1, hash_len=32, salt_len=16
        )

    def hash_password(self, password: str) -> str:
        """Хеширует пароль."""
        return self.ph.hash(password=password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Проверяет соответствие пароля его хешу."""
        try:
            return self.ph.verify(hash=hashed_password, password=plain_password)
        except VerifyMismatchError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неправильный логин или пароль.",
            )


class JwtTokenHandler:
    """Утилитарный класс для работы с JWT."""

    def __init__(self):
        self.secret_key = settings.secret_key
        self.jwt_algorithm = "HS512"

    def encode_jwt_token(self, user_id: uuid.UUID) -> Tuple:
        """
        Создает JWT токен (и уникальный ID сессии).
        """
        expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            seconds=settings.access_token_expire
        )
        to_encode = {
            "sub": str(user_id),
            "exp": expire,
            "iat": datetime.datetime.now(datetime.timezone.utc),
            "type": "access",
        }

        encoded_jwt = jwt.encode(
            to_encode, self.secret_key.get_secret_value(), algorithm=self.jwt_algorithm
        )
        return encoded_jwt

    def decode_jwt_token(self, token: str) -> dict:
        """
        Декодирует и валидирует JWT токен.
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key.get_secret_value(),
                algorithms=[self.jwt_algorithm],
            )
            return payload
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
