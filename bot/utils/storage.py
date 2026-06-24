"""Redis-backed user state storage for the bot."""
import json
import logging
from typing import Any

import redis.asyncio as aioredis

from config import settings

logger = logging.getLogger(__name__)

EXPIRY = 60 * 60 * 24 * 30  # 30 days


class UserStorage:
    """Persistent user data storage using Redis."""

    def __init__(self):
        self._redis: aioredis.Redis | None = None

    async def connect(self):
        self._redis = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )

    async def close(self):
        if self._redis:
            await self._redis.aclose()

    def _key(self, telegram_id: int) -> str:
        return f"bot:user:{telegram_id}"

    async def get_user(self, telegram_id: int) -> dict[str, Any]:
        try:
            raw = await self._redis.get(self._key(telegram_id))
            return json.loads(raw) if raw else {}
        except Exception as e:
            logger.error("Storage get error: %s", e)
            return {}

    async def set_user(self, telegram_id: int, data: dict[str, Any]) -> None:
        try:
            await self._redis.set(
                self._key(telegram_id),
                json.dumps(data),
                ex=EXPIRY,
            )
        except Exception as e:
            logger.error("Storage set error: %s", e)

    async def update_user(self, telegram_id: int, **kwargs) -> dict[str, Any]:
        data = await self.get_user(telegram_id)
        data.update(kwargs)
        await self.set_user(telegram_id, data)
        return data

    async def get_language(self, telegram_id: int) -> str:
        data = await self.get_user(telegram_id)
        return data.get("language", "en")

    async def get_token(self, telegram_id: int) -> str | None:
        data = await self.get_user(telegram_id)
        return data.get("access_token")


user_storage = UserStorage()
