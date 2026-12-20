from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
import redis
import redis.asyncio as aioredis
from redis.asyncio import ConnectionPool as AsyncConnectionPool

from app.settings import settings


class RedisManager:

    def __init__(self):
        self._async_pool = AsyncConnectionPool.from_url(
            settings.redis_settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
        )
        self._sync_pool = redis.ConnectionPool.from_url(
            settings.redis_settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            max_connections=10,
        )

    async def get_async_client(self) -> AsyncGenerator[aioredis.Redis, None]:
        """FastAPI dependency. Клиент создаётся из пула, не закрывает пул."""
        client = aioredis.Redis(connection_pool=self._async_pool)
        try:
            yield client
        finally:
            await client.aclose()

    def get_sync_client(self) -> redis.Redis:
        """Синк клиент например для Celery tasks. Вызывать напрямую."""
        return redis.Redis(connection_pool=self._sync_pool)

    async def close(self) -> None:
        await self._async_pool.disconnect()
        self._sync_pool.disconnect()


redis_manager = RedisManager()

RedisDependency = Annotated[aioredis.Redis, Depends(redis_manager.get_async_client)]
