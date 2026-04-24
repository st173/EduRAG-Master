"""
文档问答接口
上传文档、基于文档回答问题
"""
import asyncio
import json
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.core.config import settings

router = APIRouter(prefix="/documents", tags=["documents"])


# 请求/响应模型
class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    id: str
    filename: str
    file_size: int
    status: str
    chunk_count: int
    message: str


class DocumentQuestionRequest(BaseModel):
    """文档问题请求"""
    question: str
    doc_id: Optional[str] = None
    stream: bool = True


class DocumentAnswerResponse(BaseModel):
    """文档回答响应"""
    answer: str
    sources: List[dict]
    has_answer: bool


class DocumentInfo(BaseModel):
    """文档信息"""
    id: str
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    status: str
    created_at: str


def get_doc_service():
    """获取文档服务"""
    from src.services.document_service import get_document_service
    return get_document_service()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
):
    """
    上传文档并自动解析入库

    支持: PDF, TXT, MD
    """
    # 验证文件大小
    if file.size and file.size > settings.max_file_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件大小超过限制 ({settings.max_file_size // 1024 // 1024}MB)",
        )

    # 验证文件类型
    allowed_extensions = {".pdf", ".txt", ".md", ".doc", ".docx"}
    filename = file.filename or "unknown"
    ext = "." + filename.rsplit(".", 1)[-1] if "." in filename else ""

    if ext.lower() not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"不支持的文件类型: {ext}",
        )

    # 读取文件内容
    content = await file.read()

    # 简单处理：保存文件并返回
    import uuid
    from pathlib import Path
    from datetime import datetime

    doc_id = str(uuid.uuid4())[:12]
    upload_dir = Path("data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_ext = Path(filename).suffix
    save_path = upload_dir / f"{doc_id}{file_ext}"

    with open(save_path, "wb") as f:
        f.write(content)

    # 后台处理索引（不阻塞响应）
    async def process_in_background():
        try:
            doc_service = get_doc_service()
            await doc_service.process_upload(content, filename, doc_id=doc_id)
        except Exception as e:
            print(f"后台处理失败: {e}")

    asyncio.create_task(process_in_background())

    return DocumentUploadResponse(
        id=doc_id,
        filename=filename,
        file_size=len(content),
        status="processing",
        chunk_count=0,
        message="文档已上传，正在后台处理",
    )


@router.post("/ask", response_model=DocumentAnswerResponse)
async def ask_document(
    request: DocumentQuestionRequest,
):
    """
    基于文档回答问题（非流式）

    - 如果指定 doc_id，只在该文档中搜索
    - 如果不指定，搜索所有已上传文档
    """
    doc_service = get_doc_service()

    result = await doc_service.answer_question(
        question=request.question,
        doc_id=request.doc_id,
    )

    return DocumentAnswerResponse(
        answer=result["answer"],
        sources=result["sources"],
        has_answer=result["has_answer"],
    )


@router.post("/ask/stream")
async def ask_document_stream(
    request: DocumentQuestionRequest,
):
    """
    基于文档回答问题（流式输出）
    """
    doc_service = get_doc_service()

    async def event_generator():
        try:
            async for chunk in doc_service.stream_answer(
                question=request.question,
                doc_id=request.doc_id,
            ):
                yield f"data: {json.dumps({'type': 'content', 'data': chunk})}\n\n"
                await asyncio.sleep(0.01)

            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'data': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/list")
async def list_documents():
    """
    列出所有已上传的文档
    """
    doc_service = get_doc_service()
    docs = doc_service.list_uploads()

    return {
        "total": len(docs),
        "documents": docs,
    }


@router.delete("/{doc_id}")
async def delete_document(doc_id: str):
    """
    删除文档

    注意：当前实现仅删除文件，不删除向量索引
    """
    from pathlib import Path

    doc_service = get_doc_service()
    file_path = doc_service.upload_dir / doc_id

    # 尝试查找匹配的文件
    for f in doc_service.upload_dir.iterdir():
        if f.name.startswith(doc_id):
            f.unlink()
            return {"message": "删除成功", "doc_id": doc_id}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"文档不存在: {doc_id}",
    )


@router.get("/stats")
async def get_document_stats():
    """
    获取文档统计信息
    """
    doc_service = get_doc_service()

    # 获取上传文件统计
    uploads = doc_service.list_uploads()

    return {
        "total_uploads": len(uploads),
        "upload_dir": str(doc_service.upload_dir),
    }