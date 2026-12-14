import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.utils import normalize_phone


class UserCreate(BaseModel):
    phone: str
    password: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class UserResponse(BaseModel):
    id: uuid.UUID
    phone: str
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_superuser: bool
    is_verified: bool

    # Разрешаем строить схему из ORM-объекта
    model_config = ConfigDict(from_attributes=True)
