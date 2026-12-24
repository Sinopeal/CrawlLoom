from pydantic import BaseModel, Field


class ExampleResponse(BaseModel):
    url: str = Field(description="最终请求地址（跟随重定向后）")
    statusCode: int = Field(description="上游 HTTP 状态码")
    contentType: str | None = Field(description="上游响应 Content-Type")
    title: str | None = Field(description="HTML 页面标题，未找到时为 null")
