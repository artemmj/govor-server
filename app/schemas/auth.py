import uuid

from pydantic import BaseModel, field_validator

from app.utils.phone import normalize_phone


class LoginRequestSchema(BaseModel):
    phone: str
    password: str

    @field_validator("phone", mode="before", check_fields=False)
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class RefreshRequestSchema(BaseModel):
    refresh_token: str


class LoginResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    session_id: uuid.UUID
