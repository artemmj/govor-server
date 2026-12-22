from fastapi import APIRouter, Depends, status

from app.services.auth import AuthService
from app.schemas.auth import (
    LoginRequestSchema,
    LoginResponseSchema,
    RefreshRequestSchema,
)
from app.dependencies.auth import AuthDep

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
    # authed: AuthDep,
    auth_service: AuthService = Depends(),
):
    result = await auth_service.refresh(payload)
    return LoginResponseSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        session_id=result.session_id,
    )


@router.post("/logout/", response_model=None, status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    authed: AuthDep,
    auth_service: AuthService = Depends(),
) -> str:
    await auth_service.logout(
        user_id=authed.user_id,
        session_id=authed.session_id,
    )
    return None
