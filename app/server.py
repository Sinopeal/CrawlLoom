import uvicorn
from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference
from scalar_fastapi.scalar_fastapi import Layout

from app.core.handlers import register_exception_handlers
from app.core.lifespan import lifespan
from app.spiders.douyin.router import douyin_router
from app.spiders.example.router import example_router


class CrawlLoomAPI(FastAPI):
    def openapi(self):
        schema = super().openapi()
        for path_item in schema.get("paths", {}).values():
            for operation in path_item.values():
                responses = operation.get("responses", {})
                validation_response = responses.get("422", {})
                if validation_response.get("description") == "Validation Error":
                    responses.pop("422")

        schemas = schema.get("components", {}).get("schemas", {})
        schemas.pop("HTTPValidationError", None)
        schemas.pop("ValidationError", None)
        return schema


app = CrawlLoomAPI(lifespan=lifespan, title="CrawlLoom",)

app.include_router(douyin_router, prefix="/douyin", tags=["Douyin"])
app.include_router(example_router, tags=["Example"])

register_exception_handlers(app)


@app.get("/scalar", include_in_schema=False)
async def scalar_html():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
        layout=Layout.MODERN,
        hide_models=True,
        hide_download_button=False,
        dark_mode=False,
        show_sidebar=True,
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("app.server:app", host="0.0.0.0", port=5000, loop="uvloop", http="httptools", timeout_keep_alive=30)
