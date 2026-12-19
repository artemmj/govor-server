from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import HTTPException, status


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
