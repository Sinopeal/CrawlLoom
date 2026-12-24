from typing import Annotated

from fastapi import Depends, Query, Request

from app.core.dependencies import dependencies
from app.core.router import RequestId, make_router
from app.spiders.example.schemas.request import ExampleRequest
from app.spiders.example.schemas.response import ExampleResponse
from app.spiders.example.service import ExampleService

example_router = make_router(
    dependencies=[dependencies],
)


def get_example_service(request: Request) -> ExampleService:
    return request.app.state.services.get(ExampleService)


ServiceDep = Annotated[ExampleService, Depends(get_example_service)]


@example_router.get(
    "/example",
    summary="Fetch a web page",
    description="Fetch a URL through ExampleService. Defaults to https://example.com/.",
)
async def example_get(
    *,
    obj: Annotated[ExampleRequest, Query()],
    request_id: RequestId,
    service: ServiceDep,
) -> ExampleResponse:
    return await service.get_example(obj)
