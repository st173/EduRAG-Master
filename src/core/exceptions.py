"""
异常处理模块
"""
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """错误响应模型"""
    code: str
    message: str
    detail: str = ""


class EduRAGException(Exception):
    """EduRAG 基础异常"""

    def __init__(
        self,
        code: str = "INTERNAL_ERROR",
        message: str = "内部服务器错误",
        detail: str = "",
        status_code: int = 500,
    ):
        self.code = code
        self.message = message
        self.detail = detail
        self.status_code = status_code
        super().__init__(message)


class DocumentNotFoundError(EduRAGException):
    """文档未找到"""

    def __init__(self, doc_id: str):
        super().__init__(
            code="DOCUMENT_NOT_FOUND",
            message="文档未找到",
            detail=f"文档 ID: {doc_id}",
            status_code=404,
        )


class VectorSearchError(EduRAGException):
    """向量检索错误"""

    def __init__(self, detail: str = ""):
        super().__init__(
            code="VECTOR_SEARCH_ERROR",
            message="向量检索失败",
            detail=detail,
            status_code=500,
        )


class LLMError(EduRAGException):
    """LLM 调用错误"""

    def __init__(self, detail: str = ""):
        super().__init__(
            code="LLM_ERROR",
            message="大模型调用失败",
            detail=detail,
            status_code=500,
        )


class RateLimitError(EduRAGException):
    """限流错误"""

    def __init__(self, retry_after: int = 60):
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message="请求过于频繁",
            detail=f"请在 {retry_after} 秒后重试",
            status_code=429,
        )
        self.retry_after = retry_after


class ParsingError(EduRAGException):
    """解析错误"""

    def __init__(self, detail: str = ""):
        super().__init__(
            code="PARSING_ERROR",
            message="文档解析失败",
            detail=detail,
            status_code=400,
        )


async def edurag_exception_handler(
    request: Request,
    exc: EduRAGException,
) -> JSONResponse:
    """EduRAG 异常处理器"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message,
            "detail": exc.detail,
        },
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """通用异常处理器"""
    return JSONResponse(
        status_code=500,
        content={
            "code": "INTERNAL_ERROR",
            "message": "内部服务器错误",
            "detail": str(exc) if exc else "",
        },
    )
