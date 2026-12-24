import re
from typing import Optional

from pydantic import BaseModel, field_validator, Field, validator

VIDEO_PATTERN = re.compile(
    r"^https://(?:www\.)?(?:iesdouyin|douyin)\.com/(?:share/)?video/(\d+)/?(?:\?.*)?$"
)


def extract_aweme_id(url: str) -> str:
    match = VIDEO_PATTERN.match(url)
    if match is None:
        raise ValueError("URL格式错误")
    return match.group(1)


class DouyinVideoSchema(BaseModel):
    url: str

    @field_validator('url')
    @classmethod
    def check_url_format(cls, v: str) -> str:
        if VIDEO_PATTERN.match(v):
            return v
        else:
            raise ValueError("URL格式错误")


class DouyinPostSchema(BaseModel):
    sec_user_id: str
    max_cursor: str = "0"


class DouyinSearchSchema(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=100, description="搜索关键词")
    offset: int = Field(default=0, ge=0, le=1000, description="分页偏移量")
    sort_type: Optional[str] = Field(
        default="0",
        description="排序方式：0-综合(默认)，1-最多点赞，2-最新发布"
    )
    publish_time: Optional[str] = Field(
        default="0",
        description="发布时间：0-不限(默认)，1-一天内，7-一周内，180-半年内"
    )
    filter_duration: Optional[str] = Field(
        default="",
        description="视频时长：''-不限(默认)，0-1-一分钟以下，1-5-1-5分钟，5-10000-5分钟以上"
    )
    search_range: Optional[str] = Field(
        default="0",
        description="搜索范围：0-不限(默认)，1-最近看过，2-还未看过，3-关注的人"
    )

    @field_validator('sort_type')
    def validate_sort_type(cls, v):
        if v is not None and v not in ["0", "1", "2"]:
            raise ValueError('sort_type 必须是 "0"(综合), "1"(最多点赞), "2"(最新发布) 中的一个')
        return v

    @field_validator('publish_time')
    def validate_publish_time(cls, v):
        if v is not None and v not in ["0", "1", "7", "180"]:
            raise ValueError('publish_time 必须是 "0"(不限), "1"(一天内), "7"(一周内), "180"(半年内) 中的一个')
        return v

    @field_validator('filter_duration')
    def validate_filter_duration(cls, v):
        valid_values = ["", "0-1", "1-5", "5-10000"]
        if v is not None and v not in valid_values:
            raise ValueError(
                'filter_duration 必须是 ""(不限), "0-1"(一分钟以下), "1-5"(1-5分钟), "5-10000"(5分钟以上) 中的一个')
        return v

    @field_validator('search_range')
    def validate_search_range(cls, v):
        if v is not None and v not in ["0", "1", "2", "3"]:
            raise ValueError('search_range 必须是 "0"(不限), "1"(最近看过), "2"(还未看过), "3"(关注的人) 中的一个')
        return v
