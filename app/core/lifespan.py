from contextlib import asynccontextmanager
from typing import cast

from fastapi import FastAPI
from loguru import logger
from starlette.datastructures import State

from app.core.db import build_mongo, build_redis
from app.core.service_registry import ServiceRegistry
from app.core.settings import settings
from app.core.telemetry import MongoTelemetry
from app.spiders.douyin.service import DouyinService
from app.spiders.example.service import ExampleService


@asynccontextmanager
async def lifespan(app: FastAPI):
    state: State = cast(State, app.state)  # type: ignore[attr-defined]

    redis = build_redis()
    state.redis = redis
    state.mongo = None
    state.telemetry = None
    state.services = None
    mongo = None
    telemetry: MongoTelemetry | None = None
    services = ServiceRegistry()
    try:
        if settings.mongo_telemetry_enabled:
            mongo = build_mongo()
            telemetry = MongoTelemetry(mongo[settings.db_name])
            telemetry.start()
            state.mongo = mongo
            state.telemetry = telemetry

        services.add(DouyinService(redis=redis, telemetry=telemetry))
        services.add(ExampleService(redis=redis, telemetry=telemetry))
        state.services = services
        await services.startup()
        yield
    finally:
        await services.aclose()
        if telemetry is not None:
            try:
                await telemetry.aclose()
            except Exception as e:
                logger.error(f"Close Mongo telemetry failed: {e}")
        if mongo is not None:
            try:
                mongo.close()
            except Exception as e:
                logger.error(f"Close mongo failed: {e}")
        try:
            await redis.aclose()
        except Exception as e:
            logger.error(f"Close redis failed: {e}")
        state.services = None
        state.telemetry = None
        state.mongo = None
        state.redis = None
