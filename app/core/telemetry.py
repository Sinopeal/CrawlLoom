import asyncio
from typing import Any, Protocol

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.workers.mongo import mongo_worker


class TelemetryRecorder(Protocol):
    """Optional sink for request-level telemetry events."""

    async def record(self, collection: str, document: dict[str, Any]) -> None:
        ...


class MongoTelemetry:
    """Own the Mongo telemetry queue and its background worker."""

    def __init__(self, database: AsyncIOMotorDatabase):
        self._database = database
        self._queue: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
        self._worker: asyncio.Task[None] | None = None

    def start(self) -> None:
        if self._worker is not None:
            raise RuntimeError("Mongo telemetry is already started")
        self._worker = asyncio.create_task(
            mongo_worker(self._queue, self._database),
            name="mongo-telemetry",
        )

    async def record(self, collection: str, document: dict[str, Any]) -> None:
        if self._worker is None or self._worker.done():
            raise RuntimeError("Mongo telemetry is not running")
        await self._queue.put(
            {
                "collection": collection,
                "document": document,
            }
        )

    async def aclose(self) -> None:
        worker = self._worker
        if worker is None:
            return

        if worker.done():
            self._worker = None
            worker.result()
            return

        await self._queue.put(None)
        try:
            await worker
        finally:
            self._worker = None
