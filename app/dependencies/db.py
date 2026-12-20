from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.settings import settings


class DbDependency:
    def __init__(self) -> None:
        self._engine = create_async_engine(
            url=settings.db_settings.db_url,
            echo=settings.db_settings.db_echo,
            pool_pre_ping=True,  # чек живость соединения перед выдачей из пула
        )
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,  # объекты доступны после commit
        )

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        # для тестов/скриптов/Celery
        return self._session_factory

    async def get_session(self) -> AsyncIterator[AsyncSession]:
        """FastAPI-зависимость: одна сессия на запрос."""
        async with self._session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    async def close(self) -> None:
        await self._engine.dispose()  # graceful-закрытие


db_dependency = DbDependency()

DbSessionDep = Annotated[AsyncSession, Depends(db_dependency.get_session)]
