import uuid
from datetime import datetime, date
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator

from app.utils import normalize_phone


class UserCreateSchema(BaseModel):
    phone: str
    password: str

    @field_validator("phone", mode="before")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class UserUpdateSchema(BaseModel):
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None
    is_verified: Optional[bool] = None
    is_banned: Optional[bool] = None

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    birth_date: Optional[date] = None
    about: Optional[str] = None

    model_config = ConfigDict(extra="forbid")

    @field_validator("phone", mode="before")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class UserResponseSchema(BaseModel):
    id: uuid.UUID
    phone: str
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_superuser: bool
    is_verified: bool
    is_banned: bool

    first_name: Optional[str]
    last_name: Optional[str]
    birth_date: Optional[date]
    about: Optional[str]

    # Разрешаем строить схему из ORM-объекта
    model_config = ConfigDict(from_attributes=True)
