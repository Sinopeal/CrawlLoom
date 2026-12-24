from __future__ import annotations

import json
from typing import Any, Optional

from loguru import logger
from redis.asyncio import Redis, RedisCluster

MAX_FAILED_TIMES = 3
RedisClient = Redis | RedisCluster


class CookieSession:
    def __init__(self, key: str, redis_: RedisClient, cookies_data: dict[str, Any]):
        self.key = key
        self.redis = redis_
        self.cookies_data = cookies_data

    async def __aenter__(self) -> dict[str, Any]:
        self.cookies_data["used_times"] += 1
        return self.cookies_data["data"]

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.cookies_data["failed_times"] += 1
        else:
            self.cookies_data["failed_times"] = 0

        if self.cookies_data["failed_times"] < MAX_FAILED_TIMES:
            try:
                await self.redis.lpush(self.key, json.dumps(self.cookies_data))
            except Exception as e:
                # A failed write-back must not turn a completed request into an error.
                logger.error(f"[{self.key}] Failed to write cookies back: {e}")


class CookieStore:
    def __init__(self, redis: RedisClient):
        self.redis = redis

    async def br_pop(
            self,
            key: str,
            timeout: float = 3,
    ) -> Optional[CookieSession]:
        row = await self.redis.brpop([key], timeout=timeout)
        if row is None:
            return
        _, raw = row
        return CookieSession(
            key=key,
            redis_=self.redis,
            cookies_data=json.loads(raw)
        )
