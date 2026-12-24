from typing import cast

from fastapi import Header, Request
from loguru import logger
from redis.exceptions import RedisError
from starlette.datastructures import State

from app.core.exception import AuthError, RateLimitError, ServerError
from app.core.settings import settings


async def verify_auth(
    auth: str = Header(alias="X-Auth"),
) -> None:
    if auth not in settings.auth_string:
        raise AuthError()


async def check_rate_limit(
    request: Request,
    auth: str = Header(alias="X-Auth"),
) -> None:
    state: State = cast(State, request.app.state)
    try:
        requests = await state.redis.hincrby(settings.requests_key, auth, 1)
    except (RedisError, OSError) as e:
        logger.error(f"Rate limit check failed: {e}")
        raise ServerError() from e
    if requests > settings.requests_limit:
        raise RateLimitError()


async def dependencies(
    request: Request,
    auth: str = Header(alias="X-Auth"),
) -> None:
    await verify_auth(auth=auth)
    await check_rate_limit(request, auth=auth)
