import logging

from fastapi import status, APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.dependencies.db import SessionDep
from app.models import User
from app.schemas.users import UserCreate, UserResponse
from app.handlers.auth import AuthHandler

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users")


@router.get("")
async def users(session: SessionDep):
    query = select(User.id, User.created_at, User.updated_at, User.phone)
    results = await session.execute(query)
    return results.mappings().all()


@router.post(
    "", response_model=UserResponse, status_code=status.HTTP_201_CREATED,
)
async def create_user(payload: UserCreate, session: SessionDep):
    auth_handler = AuthHandler()
    user = User(
        phone=payload.phone,
        hashed_password=auth_handler.get_password_hash(payload.password),
    )
    session.add(user)

    try:
        await session.flush()
    except IntegrityError as exc:
        logger.warning(exc)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Телефон уже зареган.",
        )

    await session.refresh(user)
    logger.info(f"Пользователь успешно зареган: {user.phone}")
    return user
