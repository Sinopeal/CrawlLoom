import functools
from typing import Annotated, Any, Callable, Sequence

from fastapi import APIRouter, Depends, Header
from fastapi.routing import APIRoute
from fastapi.utils import DefaultPlaceholder

from app.core.schemas import ApiResponse, business_responses

RequestId = Annotated[str, Header(alias="X-Request-ID")]


def _wrap_endpoint(endpoint: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(endpoint)
    async def wrapped(*args: Any, **kwargs: Any) -> ApiResponse:
        data = await endpoint(*args, **kwargs)
        if isinstance(data, ApiResponse):
            return data
        return ApiResponse(
            code=200,
            message="Success",
            data=data,
            requestId=kwargs.get("request_id", ""),
        )
    return wrapped


class _ApiResponseRoute(APIRoute):
    def __init__(
        self,
        path: str,
        endpoint: Callable[..., Any],
        *,
        response_model: Any = None,
        **kwargs: Any,
    ) -> None:
        if isinstance(response_model, DefaultPlaceholder):
            response_model = ApiResponse
        super().__init__(
            path,
            _wrap_endpoint(endpoint),
            response_model=response_model,
            **kwargs,
        )


def make_router(
    *,
    dependencies: Sequence[Callable[..., Any]] = (),
) -> APIRouter:
    return APIRouter(
        route_class=_ApiResponseRoute,
        responses=business_responses,
        dependencies=[Depends(dep) for dep in dependencies],
    )
