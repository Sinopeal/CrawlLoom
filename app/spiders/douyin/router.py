from typing import Annotated

from fastapi import Depends, HTTPException, Request

from app.core.dependencies import dependencies
from app.core.router import RequestId, make_router
from app.spiders.douyin.schemas.request import DouyinVideoSchema, DouyinPostSchema, DouyinSearchSchema
from app.spiders.douyin.service import DouyinService

douyin_router = make_router(
    dependencies=[dependencies],
)


def get_douyin_service(request: Request) -> DouyinService:
    return request.app.state.services.get(DouyinService)


ServiceDep = Annotated[DouyinService, Depends(get_douyin_service)]


@douyin_router.post("/detail")
async def douyin_detail(*, obj: DouyinVideoSchema, request_id: RequestId, service: ServiceDep):
    raise HTTPException(status_code=501, detail="Integration is not included in the public build")


@douyin_router.post("/post")
async def douyin_post(*, obj: DouyinPostSchema, request_id: RequestId, service: ServiceDep):
    raise HTTPException(status_code=501, detail="Integration is not included in the public build")


@douyin_router.post("/search")
async def douyin_search(*, obj: DouyinSearchSchema, request_id: RequestId, service: ServiceDep):
    raise HTTPException(status_code=501, detail="Integration is not included in the public build")
