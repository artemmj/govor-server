from fastapi import APIRouter, Depends

from app.services.auth import AuthService
from app.schemas.auth import (
    LoginRequestSchema,
    LoginResponseSchema,
    RefreshRequestSchema,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login/", response_model=LoginResponseSchema)
async def login(
    creds: LoginRequestSchema,
    auth_service: AuthService = Depends(),
):
    result = await auth_service.login(creds)
    return LoginResponseSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        session_id=result.session_id,
    )


@router.post("/refresh/", response_model=LoginResponseSchema)
async def refresh(
    payload: RefreshRequestSchema,
    auth_service: AuthService = Depends(),
):
    result = await auth_service.refresh(payload)
    return LoginResponseSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        session_id=result.session_id,
    )
