"""
文档服务
处理文档上传、解析、向量化存储
"""
import asyncio
import hashlib
import os
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any, AsyncGenerator

from src.core.config import settings
from src.core.exceptions import ParsingError
from src.services.parsing.pdf_parser import PDFParser, ParsedDocument
from src.services.knowledge_base import KnowledgeBaseService

# 线程池用于CPU密集型任务
_executor = ThreadPoolExecutor(max_workers=2)


@dataclass
class UploadedDocument:
    """上传的文档"""
    id: str
    filename: str
    file_path: str
    file_type: str
    file_size: int
    content_hash: str
    status: str  # pending, processing, completed, failed
    chunk_count: int
    created_at: str
    metadata: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DocumentService:
    """文档服务"""

    def __init__(self):
        self.upload_dir = Path("data/uploads")
        self.upload_dir.mkdir(parents=True, exist_ok=True)

        self.pdf_parser = PDFParser()
        self.kb_service: Optional[KnowledgeBaseService] = None

    async def _get_kb_service(self) -> KnowledgeBaseService:
        """获取知识库服务"""
        if self.kb_service is None:
            self.kb_service = KnowledgeBaseService()
            await self.kb_service.retriever.initialize()
        return self.kb_service

    def _get_file_type(self, filename: str) -> str:
        """获取文件类型"""
        ext = Path(filename).suffix.lower()
        type_map = {
            ".pdf": "pdf",
            ".txt": "text",
            ".doc": "doc",
            ".docx": "docx",
            ".md": "markdown",
        }
        return type_map.get(ext, "unknown")

    async def save_upload(
        self,
        file_content: bytes,
        filename: str,
        doc_id: Optional[str] = None,
    ) -> UploadedDocument:
        """
        保存上传的文件

        Args:
            file_content: 文件内容
            filename: 文件名
            doc_id: 可选的文档ID

        Returns:
            UploadedDocument: 上传的文档信息
        """
        # 生成文档ID
        doc_id = doc_id or str(uuid.uuid4())[:12]

        # 计算内容哈希
        content_hash = hashlib.sha256(file_content).hexdigest()

        # 获取文件类型
        file_type = self._get_file_type(filename)

        # 保存文件
        file_ext = Path(filename).suffix
        save_path = self.upload_dir / f"{doc_id}{file_ext}"

        with open(save_path, "wb") as f:
            f.write(file_content)

        # 创建文档记录
        doc = UploadedDocument(
            id=doc_id,
            filename=filename,
            file_path=str(save_path),
            file_type=file_type,
            file_size=len(file_content),
            content_hash=content_hash,
            status="pending",
            chunk_count=0,
            created_at=datetime.now().isoformat(),
            metadata={},
        )

        return doc

    async def parse_document(
        self,
        doc: UploadedDocument,
    ) -> ParsedDocument:
        """
        解析文档

        Args:
            doc: 上传的文档

        Returns:
            ParsedDocument: 解析后的文档
        """
        loop = asyncio.get_event_loop()

        if doc.file_type == "pdf":
            # PDF 解析是CPU密集型任务，在线程池中运行
            return await loop.run_in_executor(
                _executor,
                self.pdf_parser.parse_sync,
                doc.file_path
            )
        elif doc.file_type == "text":
            return await self._parse_text(doc.file_path)
        elif doc.file_type == "markdown":
            return await self._parse_text(doc.file_path)
        else:
            raise ParsingError(f"不支持的文件类型: {doc.file_type}")

    async def _parse_text(self, file_path: str) -> ParsedDocument:
        """解析文本文件"""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 计算哈希
        content_hash = hashlib.sha256(content.encode()).hexdigest()

        # 分块
        chunks = []
        text_len = len(content)
        start = 0
        chunk_size = settings.chunk_size
        overlap = settings.chunk_overlap

        while start < text_len:
            end = min(start + chunk_size, text_len)
            chunk_text = content[start:end].strip()
            if chunk_text:
                from src.services.parsing.pdf_parser import ParsedChunk
                chunks.append(ParsedChunk(
                    content=chunk_text,
                    page_number=1,
                    char_start=start,
                    char_end=end,
                ))

            # 移动到下一个位置
            next_start = end - overlap
            if next_start <= start:
                # 确保前进
                next_start = end
            if next_start >= text_len:
                break
            start = next_start

        return ParsedDocument(
            file_path=file_path,
            content_hash=content_hash,
            total_pages=1,
            chunks=chunks,
            metadata={"file_type": "text"},
        )

    async def index_document(
        self,
        doc: UploadedDocument,
        parsed: ParsedDocument,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        """
        将文档索引到知识库

        Args:
            doc: 上传的文档
            parsed: 解析后的文档
            metadata: 额外元数据

        Returns:
            int: 索引的块数
        """
        kb = await self._get_kb_service()

        # 准备数据
        chunk_ids = []
        chunk_contents = []
        chunk_metadatas = []

        base_metadata = {
            "document_id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
        }
        if metadata:
            base_metadata.update(metadata)

        for i, chunk in enumerate(parsed.chunks):
            chunk_id = f"{doc.id}_{i}"
            chunk_ids.append(chunk_id)
            chunk_contents.append(chunk.content)

            chunk_metadata = base_metadata.copy()
            chunk_metadata["chunk_index"] = i
            chunk_metadata["page_number"] = chunk.page_number
            chunk_metadatas.append(chunk_metadata)

        # 添加到知识库
        if chunk_contents:
            await kb.retriever.add_documents(
                documents=chunk_contents,
                doc_ids=chunk_ids,
                metadata=chunk_metadatas,
            )

        return len(chunk_contents)

    async def process_upload(
        self,
        file_content: bytes,
        filename: str,
        metadata: Optional[Dict[str, Any]] = None,
        doc_id: Optional[str] = None,
    ) -> UploadedDocument:
        """
        处理上传的完整流程

        Args:
            file_content: 文件内容
            filename: 文件名
            metadata: 额外元数据
            doc_id: 可选的文档ID

        Returns:
            UploadedDocument: 处理后的文档信息
        """
        # 保存文件
        doc = await self.save_upload(file_content, filename, doc_id=doc_id)
        doc.status = "processing"

        try:
            # 解析文档
            parsed = await self.parse_document(doc)

            # 检查是否有解析结果
            if not parsed.chunks:
                doc.status = "completed"
                doc.chunk_count = 0
                doc.metadata = {"warning": "文档无文本内容"}
                return doc

            # 索引到知识库
            chunk_count = await self.index_document(doc, parsed, metadata)

            doc.status = "completed"
            doc.chunk_count = chunk_count
            doc.metadata = parsed.metadata

        except Exception as e:
            doc.status = "failed"
            doc.metadata["error"] = str(e)
            import traceback
            traceback.print_exc()

        return doc

    async def answer_question(
        self,
        question: str,
        doc_id: Optional[str] = None,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        基于文档回答问题

        Args:
            question: 问题
            doc_id: 文档ID（可选，不指定则搜索所有文档）
            top_k: 返回数量

        Returns:
            Dict: 包含答案和来源
        """
        kb = await self._get_kb_service()

        # 构建过滤条件
        filters = None
        if doc_id:
            filters = {"document_id": doc_id}

        # 搜索
        results = await kb.search(question, top_k=top_k, filters=filters)

        # 如果没有结果
        if not results:
            return {
                "answer": "抱歉，在文档中没有找到相关信息。",
                "sources": [],
                "has_answer": False,
            }

        # 构建上下文
        context_parts = []
        sources = []

        for i, r in enumerate(results[:3]):
            content = r["content"]
            meta = r.get("metadata", {})
            filename = meta.get("filename", "未知文档")
            page = meta.get("page_number", "")

            context_parts.append(f"【文档片段 {i+1}】\n{content}")
            sources.append({
                "document_id": meta.get("document_id", ""),
                "filename": filename,
                "page": page,
                "content_preview": content[:100] + "..." if len(content) > 100 else content,
                "score": r.get("score", 0),
            })

        context = "\n\n".join(context_parts)

        # 使用LLM生成答案
        from openai import AsyncOpenAI

        llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
        )

        prompt = f"""基于以下文档内容回答问题。如果文档中没有相关信息，请明确说明。

文档内容:
{context}

问题: {question}

请提供准确、详细的回答，并标注信息来源。"""

        response = await llm.chat.completions.create(
            model=settings.model_name,
            messages=[
                {"role": "system", "content": "你是一个专业的文档问答助手，请基于提供的文档内容准确回答问题。"},
                {"role": "user", "content": prompt},
            ],
            max_tokens=settings.max_tokens,
            temperature=0.3,
        )

        answer = response.choices[0].message.content

        return {
            "answer": answer,
            "sources": sources,
            "has_answer": True,
        }

    async def stream_answer(
        self,
        question: str,
        doc_id: Optional[str] = None,
        top_k: int = 5,
    ) -> AsyncGenerator[str, None]:
        """
        流式回答问题

        Args:
            question: 问题
            doc_id: 文档ID
            top_k: 返回数量

        Yields:
            str: 回答片段
        """
        kb = await self._get_kb_service()

        # 构建过滤条件
        filters = None
        if doc_id:
            filters = {"document_id": doc_id}

        # 搜索
        results = await kb.search(question, top_k=top_k, filters=filters)

        # 如果没有结果
        if not results:
            yield "抱歉，在文档中没有找到相关信息。"
            return

        # 构建上下文
        context_parts = []
        sources = []

        for i, r in enumerate(results[:3]):
            content = r["content"]
            meta = r.get("metadata", {})
            filename = meta.get("filename", "未知文档")

            context_parts.append(f"【文档片段 {i+1}】\n{content}")
            sources.append({
                "filename": filename,
                "content_preview": content[:100],
            })

        context = "\n\n".join(context_parts)

        # 使用LLM流式生成答案
        from openai import AsyncOpenAI

        llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
        )

        prompt = f"""基于以下文档内容回答问题。

文档内容:
{context}

问题: {question}

请提供准确、详细的回答。"""

        stream = await llm.chat.completions.create(
            model=settings.model_name,
            messages=[
                {"role": "system", "content": "你是一个专业的文档问答助手。"},
                {"role": "user", "content": prompt},
            ],
            max_tokens=settings.max_tokens,
            temperature=0.3,
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

        # 输出来源
        yield "\n\n---\n**参考来源:**\n"
        seen_files = set()
        for s in sources:
            if s["filename"] not in seen_files:
                yield f"- {s['filename']}\n"
                seen_files.add(s["filename"])

    def list_uploads(self) -> List[Dict[str, Any]]:
        """列出所有上传的文档"""
        docs = []
        for file_path in self.upload_dir.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                docs.append({
                    "filename": file_path.name,
                    "file_path": str(file_path),
                    "file_size": stat.st_size,
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
        return docs


# 全局实例
_doc_service: Optional[DocumentService] = None


def get_document_service() -> DocumentService:
    """获取文档服务实例"""
    global _doc_service
    if _doc_service is None:
        _doc_service = DocumentService()
    return _doc_service