import asyncio
from typing import Any, ClassVar

from loguru import logger

from app.core.cookies.store import RedisClient
from app.core.telemetry import TelemetryRecorder


class BaseService:
    """Shared lifecycle and telemetry for one crawling service.

    The base class intentionally knows nothing about platform-specific routes,
    cookies, signing, parsing, or HTTP clients. Each service owns those details
    and its own resources.
    """

    name: ClassVar[str]

    def __init__(
        self,
        *,
        redis: RedisClient,
        telemetry: TelemetryRecorder | None = None,
    ) -> None:
        if not getattr(self, "name", ""):
            raise ValueError(f"{type(self).__name__} must define a non-empty name")
        self._redis = redis
        self._telemetry = telemetry
        self._closed = False
        self._close_lock = asyncio.Lock()

    @property
    def redis(self) -> RedisClient:
        return self._redis

    @property
    def telemetry(self) -> TelemetryRecorder | None:
        return self._telemetry

    async def startup(self) -> None:
        """Optionally initialize resources after all services are registered."""

    async def aclose(self) -> None:
        async with self._close_lock:
            if self._closed:
                return
            await self.on_close()
            self._closed = True

    async def on_close(self) -> None:
        """Release resources owned by this service, if it owns any."""

    async def record(self, document: dict[str, Any]) -> None:
        if self._telemetry is None:
            return
        try:
            await self._telemetry.record(self.name, document)
        except Exception as e:
            logger.error(f"[{self.name}] Mongo telemetry write failed: {e}")
