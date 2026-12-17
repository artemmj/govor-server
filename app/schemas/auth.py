from pydantic import BaseModel, field_validator

from app.utils.phone import normalize_phone


class LoginRequest(BaseModel):
    phone: str
    password: str

    @field_validator("phone", mode="before", check_fields=False)
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class LoginResponse(BaseModel):
    access_token: str
    # session_id: str
