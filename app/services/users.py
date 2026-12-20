import uuid
from collections.abc import Sequence
from dataclasses import dataclass

from fastapi import status, HTTPException
from sqlalchemy.exc import IntegrityError

from app.dao.users import UsersDAO
from app.dependencies.db import DbSessionDep
from app.handlers.password_hash import PasswordHashHandler
from app.models.users import User
from app.schemas.users import UserCreateSchema, UserResponseSchema, UserUpdateSchema


@dataclass(frozen=True)
class ListUsersResult:
    items: Sequence[User]
    total: int
    limit: int
    offset: int

    @property
    def has_next(self) -> bool:
        return self.offset + self.limit < self.total


class UsersService:
    def __init__(self, session: DbSessionDep) -> None:
        self._users_dao = UsersDAO(session)
        self._password_hasher = PasswordHashHandler()

    async def create_user(self, payload: UserCreateSchema) -> UserResponseSchema:
        payload = payload.model_dump()
        hashed_password = self._password_hasher.hash_password(payload.pop("password"))
        payload["hashed_password"] = hashed_password

        try:
            instance = await self._users_dao.create(**payload)
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Пользователь уже зареган.",
            )

        return UserResponseSchema.model_validate(instance)

    async def get_user_by_id(self, user_id: uuid.UUID) -> UserResponseSchema:
        user = await self._users_dao.get_by_id(id=user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден."
            )
        return user

    async def get_all_users(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> ListUsersResult:
        users = await self._users_dao.get_all(limit=limit, offset=offset)
        users_count = await self._users_dao.count()

        return ListUsersResult(
            items=users,
            total=users_count,
            limit=limit,
            offset=offset,
        )

    async def update_user(
        self,
        user_id: uuid.UUID,
        payload: UserUpdateSchema,
    ) -> UserResponseSchema:
        payload = payload.model_dump(exclude_unset=True)
        instance = await self._users_dao.get_by_id(id=user_id)
        instance = await self._users_dao.update(instance, **payload)
        return UserResponseSchema.model_validate(instance)

    async def delete_user(self, user_id: uuid.UUID) -> None:
        instance = await self._users_dao.get_by_id(id=user_id)
        await self._users_dao.delete(instance)
