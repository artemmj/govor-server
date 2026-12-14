import logging

from fastapi import APIRouter, status
from fastapi.exceptions import HTTPException
from sqlalchemy import select

from app.dependencies.db import SessionDep
from app.models import User
from app.schemas.auth import LoginRequest, LoginResponse
from app.handlers.auth import AuthHandler

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth")


@router.post("/login/", response_model=LoginResponse)
async def login(creds: LoginRequest, session: SessionDep):
    auth_handler = AuthHandler()
    result = await session.execute(select(User).where(User.phone == creds.phone))
    user = result.scalar_one_or_none()
    if not user or not auth_handler.verify_password(creds.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Не удалось залогиниться.",
        )

    token, session_id = auth_handler.create_access_token(user.id)
    return LoginResponse(access_token=token, session_id=session_id)
