"""
文档管理接口
"""
import asyncio
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from pydantic import BaseModel

from src.api.deps import get_current_user
from src.core.config import settings
from src.core.exceptions import ParsingError
from src.models.document import Document, DocumentType, ExamType, DocumentCreate, DocumentRead
from src.core.security import TokenData

router = APIRouter(prefix="/docs", tags=["documents"])


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    id: str
    filename: str
    status: str
    message: str


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    total: int
    documents: List[DocumentRead]


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    exam_type: ExamType = ExamType.KAOYAN,
    year: Optional[int] = None,
    user: TokenData = Depends(get_current_user),
):
    """
    上传文档

    支持: PDF, 音频, 图片
    """
    # 验证文件大小
    if file.size and file.size > settings.max_file_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件大小超过限制 ({settings.max_file_size // 1024 // 1024}MB)",
        )

    # 验证文件类型
    allowed_types = {
        "application/pdf": DocumentType.PDF,
        "audio/mpeg": DocumentType.AUDIO,
        "audio/wav": DocumentType.AUDIO,
        "image/png": DocumentType.IMAGE,
        "image/jpeg": DocumentType.IMAGE,
    }

    content_type = file.content_type or "application/octet-stream"
    if content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"不支持的文件类型: {content_type}",
        )

    # 保存文件
    import uuid
    from pathlib import Path

    doc_id = str(uuid.uuid4())
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "bin"
    save_path = Path(f"data/uploads/{doc_id}.{file_ext}")
    save_path.parent.mkdir(parents=True, exist_ok=True)

    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    # 添加后台解析任务
    # background_tasks.add_task(
    #     parse_document_task,
    #     str(save_path),
    #     doc_id,
    #     exam_type,
    #     year,
    # )

    return DocumentUploadResponse(
        id=doc_id,
        filename=file.filename,
        status="pending",
        message="文档已上传，正在后台解析",
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    exam_type: Optional[ExamType] = None,
    year: Optional[int] = None,
    is_parsed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 20,
    user: TokenData = Depends(get_current_user),
):
    """获取文档列表"""
    # TODO: 从数据库查询
    return DocumentListResponse(
        total=0,
        documents=[],
    )


@router.get("/{doc_id}", response_model=DocumentRead)
async def get_document(
    doc_id: str,
    user: TokenData = Depends(get_current_user),
):
    """获取文档详情"""
    # TODO: 从数据库查询
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"文档不存在: {doc_id}",
    )


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: str,
    user: TokenData = Depends(get_current_user),
):
    """删除文档"""
    # TODO: 从数据库删除，同时删除向量索引
    return {"message": "success"}


@router.post("/{doc_id}/reparse")
async def reparse_document(
    doc_id: str,
    background_tasks: BackgroundTasks,
    user: TokenData = Depends(get_current_user),
):
    """重新解析文档"""
    # TODO: 添加后台解析任务
    return {
        "doc_id": doc_id,
        "status": "pending",
        "message": "已提交重新解析任务",
    }


@router.get("/stats")
async def get_document_stats(
    user: TokenData = Depends(get_current_user),
):
    """获取文档统计"""
    return {
        "total": 0,
        "parsed": 0,
        "pending": 0,
        "failed": 0,
        "by_type": {
            "pdf": 0,
            "audio": 0,
            "image": 0,
        },
        "by_exam": {
            "kaoyan": 0,
            "toefl": 0,
            "ielts": 0,
        },
    }
