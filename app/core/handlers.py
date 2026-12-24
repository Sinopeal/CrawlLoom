from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exception import (
    AuthError,
    RateLimitError,
    ResourceNotFoundError,
    CookiesError,
    DataError,
    ServerError,
)
from app.core.schemas import AUTH_ERROR_CODE, NOT_FOUND_ERROR_CODE, ApiResponse


def _build_error(code: int, message: str, request_id: str | None = None) -> JSONResponse:
    return JSONResponse(
        ApiResponse(code=code, message=message, data=None, requestId=request_id or "").model_dump()
    )


async def validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return _build_error(422, "入参格式错误", request.headers.get("X-Request-ID"))


async def auth_handler(request: Request, exc: AuthError) -> JSONResponse:
    return _build_error(AUTH_ERROR_CODE, "认证失败", request.headers.get("X-Request-ID"))


async def ratelimit_handler(request: Request, exc: RateLimitError) -> JSONResponse:
    return _build_error(429, "请求数超出限制", request.headers.get("X-Request-ID"))


async def not_found_handler(request: Request, exc: ResourceNotFoundError) -> JSONResponse:
    return _build_error(NOT_FOUND_ERROR_CODE, "资源不存在", request.headers.get("X-Request-ID"))


async def cookies_error_handler(request: Request, exc: CookiesError) -> JSONResponse:
    return _build_error(500, "Cookies不可用", request.headers.get("X-Request-ID"))


async def data_error_handler(request: Request, exc: DataError) -> JSONResponse:
    return _build_error(500, "数据解析失败", request.headers.get("X-Request-ID"))


async def server_error_handler(request: Request, exc: ServerError) -> JSONResponse:
    return _build_error(500, "服务内部错误", request.headers.get("X-Request-ID"))


def register_exception_handlers(app: FastAPI) -> None:
    handlers = [
        (RequestValidationError, validation_handler),
        (AuthError, auth_handler),
        (RateLimitError, ratelimit_handler),
        (ResourceNotFoundError, not_found_handler),
        (CookiesError, cookies_error_handler),
        (DataError, data_error_handler),
        (ServerError, server_error_handler),
    ]
    for exc, handler in handlers:
        app.exception_handler(exc)(handler)
