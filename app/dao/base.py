import uuid

from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy import select, func

from app.dependencies.db import DbSessionDep
from app.models.base import Base

T = TypeVar("T", bound=Base)


class BaseDAO(Generic[T]):
    model: type[T]

    def __init__(self, sess_dep: DbSessionDep):
        self._session = sess_dep

    async def count(self) -> int:
        stmt = select(func.count()).select_from(self.model)
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_all(self, limit: int = 100, offset: int = 0) -> Sequence[T]:
        stmt = (
            select(self.model)
            .limit(limit)
            .offset(offset)
            .order_by(self.model.created_at.desc())
        )
        return await self._session.scalars(stmt)

    async def get_by_id(self, id: uuid.UUID) -> T | None:
        stmt = select(self.model).where(self.model.id == id)
        return await self._session.scalar(stmt)

    async def create(self, **kwargs) -> T:
        instance = self.model(**kwargs)
        self._session.add(instance)
        await self._session.flush()
        await self._session.refresh(instance)
        return instance

    async def update(self, instance: T, **kwargs) -> T:
        exclude_fields: set[str] = {"id", "created_at", "updated_at"}

        for key, value in kwargs.items():
            if not hasattr(instance, key):
                raise ValueError(f"Поле {key} не существует в {self.model.__name__}.")
            if key not in exclude_fields:
                setattr(instance, key, value)

        await self._session.flush()
        await self._session.refresh(instance)
        return instance

    async def delete(self, instance: T) -> None:
        await self._session.delete(instance)
        await self._session.flush()
