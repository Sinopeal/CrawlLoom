from pydantic import BaseModel, Field, HttpUrl


class ExampleRequest(BaseModel):
    url: HttpUrl = Field(
        default=HttpUrl("https://example.com/"),
        description="要抓取的 HTTP(S) 地址，默认 https://example.com/",
    )
