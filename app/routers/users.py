import uuid

from fastapi import status, APIRouter, HTTPException, Depends, Query
from sqlalchemy.exc import IntegrityError

from app.dao.users import UsersDAO
from app.dependencies.auth import GetAuthorizedUserDep
from app.schemas.users import UserCreateSchema, UserResponseSchema, UserUpdateSchema
from app.schemas.response import ApiResponseSchema, PaginationMetaSchema
from app.handlers.auth import PasswordHashHandler

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/register",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    payload: UserCreateSchema,
    pass_hash_handler: PasswordHashHandler = Depends(),
    users_dao: UsersDAO = Depends(),
):
    """Зарегистрироваться новым пользователем."""
    payload = payload.model_dump()
    hashed_password = pass_hash_handler.hash_password(payload.pop("password"))
    payload["hashed_password"] = hashed_password

    try:
        return await users_dao.create(**payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь уже зареган.",
        )


@router.get("", response_model=ApiResponseSchema[list[UserResponseSchema]])
async def list_users(
    authorized_user: GetAuthorizedUserDep,
    users_dao: UsersDAO = Depends(),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Получить список пользователей."""
    users = await users_dao.get_all(limit=limit, offset=offset)
    users_count = await users_dao.count()
    has_next = offset + limit < users_count

    return ApiResponseSchema(
        data=[UserResponseSchema.model_validate(u, from_attributes=True) for u in users],
        meta=PaginationMetaSchema(
            total=users_count,
            limit=limit,
            offset=offset,
            has_next=has_next,
        ).model_dump(),
    )


@router.get("/{user_id}", response_model=UserResponseSchema)
async def get_user_by_id(
    user_id: uuid.UUID,
    authorized_user: GetAuthorizedUserDep,
    users_dao: UsersDAO = Depends(),
):
    """Получить пользователя по айди."""
    user = await users_dao.get_by_id(id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден."
        )
    return user


@router.post(
    "",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    authorized_user: GetAuthorizedUserDep,
    payload: UserCreateSchema,
    pass_hash_handler: PasswordHashHandler = Depends(),
    users_dao: UsersDAO = Depends(),
):
    """Создать пользователя (для авторизованного пользователя)."""
    payload = payload.model_dump()
    hashed_password = pass_hash_handler.hash_password(payload.pop("password"))
    payload["hashed_password"] = hashed_password

    try:
        return await users_dao.create(**payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь уже зареган.",
        )


@router.patch(
    "/{user_id}",
    response_model=UserResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def update_user(
    user_id: uuid.UUID,
    authorized_user: GetAuthorizedUserDep,
    payload: UserUpdateSchema,
    users_dao: UsersDAO = Depends(),
):
    """Обновить пользователя."""

    payload = payload.model_dump(exclude_unset=True)
    instance = await users_dao.get_by_id(id=user_id)
    instance = await users_dao.update(instance, **payload)
    return instance


@router.delete(
    "/{user_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT
)
async def delete_user(
    user_id: uuid.UUID,
    authorized_user: GetAuthorizedUserDep,
    users_dao: UsersDAO = Depends(),
):
    """Удалить пользователя."""

    instance = await users_dao.get_by_id(id=user_id)
    await users_dao.delete(instance)
