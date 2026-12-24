import asyncio
from collections import defaultdict
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.settings import settings


async def _flush_mongo_batches(
    database: AsyncIOMotorDatabase,
    batches: dict[str, list[dict[str, Any]]],
) -> None:
    for collection_name, batch in list(batches.items()):
        if not batch:
            continue
        await database[collection_name].insert_many(batch, ordered=False)
        batch.clear()


async def mongo_worker(queue: asyncio.Queue, database: AsyncIOMotorDatabase):
    batches: dict[str, list[dict[str, Any]]] = defaultdict(list)
    while True:
        try:
            item = await asyncio.wait_for(queue.get(), timeout=settings.mongo_flush_interval)
        except asyncio.TimeoutError:
            await _flush_mongo_batches(database, batches)
            continue

        if item is None:
            break

        collection_name, document = item["collection"], item["document"]
        batches[collection_name].append(document)

        if len(batches[collection_name]) >= settings.mongo_batch_size:
            await _flush_mongo_batches(database, {collection_name: batches[collection_name]})

    await _flush_mongo_batches(database, batches)
