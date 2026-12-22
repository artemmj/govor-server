import hashlib
import json

import redis.asyncio as aioredis


class SessionStore:
    KEY_PREFIX = "session:"

    def __init__(self, redis: aioredis.Redis):
        self._redis = redis

    def _key(self, session_id: str) -> str:
        return f"{self.KEY_PREFIX}{session_id}"

    async def save(self, session_id: str, user_id: str, refresh_token: str, ttl: int):
        payload = json.dumps(
            {
                "user_id": user_id,
                "refresh_hash": hashlib.sha256(refresh_token.encode()).hexdigest(),
            }
        )
        await self._redis.set(self._key(session_id), payload, ttl)

    async def exists(self, session_id: str) -> bool:
        return bool(await self._redis.exists(self._key(session_id)))

    async def revoke(self, session_id: str):
        await self._redis.delete(self._key(session_id))

    async def get_user_id(self, session_id: str) -> str | None:
        raw = await self._redis.get(self._key(session_id))
        if raw is None:
            return None
        return json.loads(raw)["user_id"]

    async def get_refresh_hash(self, session_id: str) -> str | None:
        raw = await self._redis.get(self._key(session_id))
        if raw is None:
            return None
        return json.loads(raw)["refresh_hash"]
