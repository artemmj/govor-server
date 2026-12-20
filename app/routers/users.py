import uuid

from fastapi import status, APIRouter, Depends, Query

from app.dependencies.auth import GetAuthorizedUserDep
from app.services.users import UsersService
from app.schemas.users import UserCreateSchema, UserResponseSchema, UserUpdateSchema
from app.schemas.response import ApiResponseSchema, PaginationMetaSchema

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/register",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    payload: UserCreateSchema,
    users_service: UsersService = Depends(),
):
    """Зарегистрироваться новым пользователем."""
    return await users_service.create_user(payload)


@router.get("", response_model=ApiResponseSchema[list[UserResponseSchema]])
async def list_users(
    authorized_user: GetAuthorizedUserDep,
    users_service: UsersService = Depends(),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Получить список пользователей."""
    result = await users_service.get_all_users(limit, offset)
    return ApiResponseSchema(
        data=[
            UserResponseSchema.model_validate(u, from_attributes=True)
            for u in result.items
        ],
        meta=PaginationMetaSchema(
            total=result.total,
            limit=result.limit,
            offset=result.offset,
            has_next=result.has_next,
        ).model_dump(),
    )


@router.get("/{user_id}", response_model=UserResponseSchema)
async def get_user_by_id(
    user_id: uuid.UUID,
    authorized_user: GetAuthorizedUserDep,
    users_service: UsersService = Depends(),
):
    """Получить пользователя по айди."""
    return await users_service.get_user_by_id(user_id)


@router.post(
    "",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    authorized_user: GetAuthorizedUserDep,
    payload: UserCreateSchema,
    users_service: UsersService = Depends(),
):
    """Создать пользователя (для авторизованного пользователя)."""
    return await users_service.create_user(payload)


@router.patch(
    "/{user_id}",
    response_model=UserResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def update_user(
    authorized_user: GetAuthorizedUserDep,
    user_id: uuid.UUID,
    payload: UserUpdateSchema,
    users_service: UsersService = Depends(),
):
    """Обновить пользователя."""
    return await users_service.update_user(user_id, payload)


@router.delete(
    "/{user_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT
)
async def delete_user(
    user_id: uuid.UUID,
    authorized_user: GetAuthorizedUserDep,
    users_service: UsersService = Depends(),
):
    """Удалить пользователя."""
    await users_service.delete_user(user_id)
