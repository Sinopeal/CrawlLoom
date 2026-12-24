from typing import Any

from pydantic import BaseModel, Field


AUTH_ERROR_CODE = 40301
NOT_FOUND_ERROR_CODE = 40401


class ApiResponse(BaseModel):
    code: int = Field(
        description="业务状态码；HTTP 状态码固定为 200，通过 code 区分业务结果"
    )
    message: str
    data: Any = None
    requestId: str


business_responses = {
    200: {
        "description": "业务响应。HTTP 状态码固定为 200，通过 code 区分成功与错误。",
        "content": {
            "application/json": {
                "examples": {
                    "validationError": {
                        "summary": "入参格式错误",
                        "value": {
                            "code": 422,
                            "message": "入参格式错误",
                            "data": None,
                            "requestId": "e1b970b4-4e63-4327-bffc-0965b249563e",
                        },
                    },
                    "authError": {
                        "summary": "认证失败",
                        "value": {
                            "code": AUTH_ERROR_CODE,
                            "message": "认证失败",
                            "data": None,
                            "requestId": "e1b970b4-4e63-4327-bffc-0965b249563e",
                        },
                    },
                    "notFoundError": {
                        "summary": "资源不存在",
                        "value": {
                            "code": NOT_FOUND_ERROR_CODE,
                            "message": "资源不存在",
                            "data": None,
                            "requestId": "e1b970b4-4e63-4327-bffc-0965b249563e",
                        },
                    },
                    "rateLimitError": {
                        "summary": "请求数超出限制",
                        "value": {
                            "code": 429,
                            "message": "请求数超出限制",
                            "data": None,
                            "requestId": "e1b970b4-4e63-4327-bffc-0965b249563e",
                        },
                    },
                    "serverError": {
                        "summary": "服务内部错误",
                        "value": {
                            "code": 500,
                            "message": "服务内部错误",
                            "data": None,
                            "requestId": "e1b970b4-4e63-4327-bffc-0965b249563e",
                        },
                    },
                }
            }
        },
    }
}
