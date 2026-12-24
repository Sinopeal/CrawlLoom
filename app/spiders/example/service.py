import html
import re

import httpx

from app.core.base_service import BaseService
from app.core.cookies.store import RedisClient
from app.core.exception import ServerError
from app.core.settings import settings
from app.core.telemetry import TelemetryRecorder
from app.spiders.example.schemas.request import ExampleRequest
from app.spiders.example.schemas.response import ExampleResponse

TITLE_PATTERN = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)


class ExampleService(BaseService):
    name = "example"

    def __init__(
        self,
        *,
        redis: RedisClient,
        telemetry: TelemetryRecorder | None = None,
    ) -> None:
        super().__init__(redis=redis, telemetry=telemetry)
        self._client = httpx.AsyncClient(
            timeout=settings.request_timeout,
            follow_redirects=True,
        )

    async def on_close(self) -> None:
        await self._client.aclose()

    async def get_example(self, request: ExampleRequest) -> ExampleResponse:
        try:
            response = await self._client.get(str(request.url))
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ServerError from exc

        match = TITLE_PATTERN.search(response.text)
        title = html.unescape(match.group(1).strip()) if match else None
        result = ExampleResponse(
            url=str(response.url),
            statusCode=response.status_code,
            contentType=response.headers.get("content-type"),
            title=title,
        )
        await self.record(
            {
                "method": "GET",
                "url": result.url,
                "statusCode": result.statusCode,
            }
        )
        return result
