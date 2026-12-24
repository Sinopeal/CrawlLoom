from pydantic import BaseModel


class VideoSchema(BaseModel):
    originalUrl: str
    videoId: str
    mediaType: int
    lowest: dict
    downloadUrls: list
    coverUrl: list[str]
    duration: int | None
    cost: int
    rawData: dict | None = None


class PostSchema(BaseModel):
    pass


class SearchSchema(BaseModel):
    pass
