from fastapi import APIRouter, status
from fastapi.exceptions import HTTPException
from sqlalchemy import select

from app.dependencies.db import SessionDep
from app.models import User
from app.schemas.auth import LoginRequest, LoginResponse
from app.handlers.auth import PasswordHashHandler, JwtTokenHandler

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login/", response_model=LoginResponse)
async def login(creds: LoginRequest, session: SessionDep):
    pass_handler = PasswordHashHandler()
    jwt_handler = JwtTokenHandler()

    result = await session.execute(select(User).where(User.phone == creds.phone))
    user = result.scalar_one_or_none()
    if not user or not pass_handler.verify_password(
        creds.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Не удалось залогиниться.",
        )

    token = jwt_handler.encode_jwt_token(user.id)
    return LoginResponse(access_token=token)
