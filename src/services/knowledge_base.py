"""
知识库管理服务
文档入库、分块、向量化
"""
import asyncio
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from sqlmodel import Session, select

from src.core.config import settings
from src.models.document import Document, KnowledgeChunk, DocumentType, ExamType
from src.services.retrieval.hybrid import HybridRetriever
from src.services.retrieval.chroma_store import ChromaVectorStore


class KnowledgeBaseService:
    """知识库管理服务"""

    def __init__(self):
        self.retriever = HybridRetriever()
        self.vector_store = ChromaVectorStore()

    def _generate_id(self, content: str) -> str:
        """生成唯一 ID"""
        return hashlib.md5(content.encode()).hexdigest()[:12]

    def _split_text(
        self,
        text: str,
        chunk_size: int = None,
        overlap: int = None,
    ) -> List[Dict[str, Any]]:
        """
        分割文本为块

        Returns:
            List[Dict]: [{"content": "...", "start": 0, "end": 100}, ...]
        """
        chunk_size = chunk_size or settings.chunk_size
        overlap = overlap or settings.chunk_overlap

        # 清理文本
        text = text.strip()
        if not text:
            return []

        chunks = []
        start = 0
        text_len = len(text)
        max_iterations = text_len * 2  # 防止无限循环
        iterations = 0

        while start < text_len and iterations < max_iterations:
            iterations += 1
            end = min(start + chunk_size, text_len)

            # 尝试在句子边界分割
            if end < text_len:
                for i in range(end, min(end + 50, text_len)):
                    if text[i] in "。！？.!?\n":
                        end = i + 1
                        break

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({
                    "content": chunk_text,
                    "start": start,
                    "end": end,
                })

            # 移动到下一个位置
            new_start = end - overlap
            if new_start <= start:
                new_start = end
            if new_start >= text_len:
                break
            start = new_start

        return chunks

    async def add_document(
        self,
        title: str,
        content: str,
        source: str = "手动录入",
        exam_type: ExamType = ExamType.KAOYAN,
        year: Optional[int] = None,
        question_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        添加文档到知识库

        Args:
            title: 文档标题
            content: 文档内容
            source: 来源
            exam_type: 考试类型
            year: 年份
            question_type: 题型
            metadata: 额外元数据

        Returns:
            Dict: {"doc_id": "...", "chunk_count": 10}
        """
        # 生成文档 ID
        doc_id = self._generate_id(title + content[:100])

        # 分块
        chunks = self._split_text(content)
        chunk_count = len(chunks)

        if chunk_count == 0:
            return {
                "doc_id": doc_id,
                "title": title,
                "chunk_count": 0,
                "status": "empty",
            }

        # 准备向量存储数据
        chunk_ids = []
        chunk_contents = []
        chunk_metadatas = []

        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_{i}"
            chunk_ids.append(chunk_id)
            chunk_contents.append(chunk["content"])

            chunk_metadata = {
                "document_id": doc_id,
                "title": title,
                "source": source,
                "exam_type": exam_type.value,
                "chunk_index": i,
            }
            if year:
                chunk_metadata["year"] = str(year)
            if question_type:
                chunk_metadata["question_type"] = question_type
            if metadata:
                chunk_metadata.update(metadata)

            chunk_metadatas.append(chunk_metadata)

        # 添加到向量存储
        await self.retriever.add_documents(
            documents=chunk_contents,
            doc_ids=chunk_ids,
            metadata=chunk_metadatas,
        )

        return {
            "doc_id": doc_id,
            "title": title,
            "chunk_count": chunk_count,
            "status": "success",
        }

    async def add_documents_batch(
        self,
        documents: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        批量添加文档

        Args:
            documents: 文档列表，每个文档包含 title, content, 等字段

        Returns:
            List[Dict]: 添加结果列表
        """
        results = []
        for i, doc in enumerate(documents):
            print(f"  处理文档 {i+1}/{len(documents)}: {doc.get('title', '未知')[:30]}...")
            result = await self.add_document(
                title=doc.get("title", ""),
                content=doc.get("content", ""),
                source=doc.get("source", "批量导入"),
                exam_type=doc.get("exam_type", ExamType.KAOYAN),
                year=doc.get("year"),
                question_type=doc.get("question_type"),
                metadata=doc.get("metadata"),
            )
            results.append(result)
        return results

    async def search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        搜索知识库

        Args:
            query: 查询文本
            top_k: 返回数量
            filters: 过滤条件

        Returns:
            List[Dict]: 搜索结果
        """
        results = await self.retriever.search(
            query=query,
            top_k=top_k,
            filters=filters,
            use_rerank=False,  # 简单搜索不重排序
        )

        return [
            {
                "id": r.id,
                "content": r.content,
                "score": r.score,
                "metadata": r.metadata,
            }
            for r in results
        ]

    def get_stats(self) -> Dict[str, Any]:
        """获取知识库统计"""
        return {
            "total_chunks": self.vector_store.get_count(),
            "collection_name": self.vector_store.collection_name,
        }

    async def clear(self):
        """清空知识库"""
        self.vector_store.clear()


# 全局实例
_kb_service: Optional[KnowledgeBaseService] = None


async def get_kb_service() -> KnowledgeBaseService:
    """获取知识库服务实例"""
    global _kb_service
    if _kb_service is None:
        _kb_service = KnowledgeBaseService()
        await _kb_service.retriever.initialize()
    return _kb_service
