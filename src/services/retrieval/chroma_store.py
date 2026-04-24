"""
ChromaDB 向量存储服务
替代 Milvus，适合本地开发
"""
import asyncio
from pathlib import Path
from typing import List, Optional, Dict, Any

from src.core.config import settings


class ChromaVectorStore:
    """ChromaDB 向量存储"""

    def __init__(self, persist_dir: str = "data/chroma_db"):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        # 延迟初始化
        self._client = None
        self._embedding_func = None
        self._collection = None

        # 集合名称
        self.collection_name = settings.milvus_collection

    def _init_client(self):
        """延迟初始化客户端"""
        if self._client is None:
            from chromadb import Client, Settings
            self._client = Client(Settings(
                persist_directory=str(self.persist_dir),
                anonymized_telemetry=False,
            ))
        return self._client

    def _init_embedding_func(self):
        """延迟初始化嵌入函数"""
        if self._embedding_func is None:
            from chromadb.utils import embedding_functions
            self._embedding_func = embedding_functions.DefaultEmbeddingFunction()
        return self._embedding_func

    @property
    def client(self):
        return self._init_client()

    @property
    def embedding_func(self):
        return self._init_embedding_func()

    def get_or_create_collection(self):
        """获取或创建集合"""
        if self._collection is None:
            self._collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "EduRAG 知识库"},
            )
        return self._collection

    def add_documents(
        self,
        ids: List[str],
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ):
        """
        添加文档

        Args:
            ids: 文档 ID 列表
            documents: 文档内容列表
            metadatas: 元数据列表
        """
        if not documents:
            return 0

        collection = self.get_or_create_collection()

        # 生成向量
        embeddings = self.embedding_func(documents)

        # 添加到集合
        collection.add(
            ids=ids,
            documents=documents,
            embeddings=[e.tolist() for e in embeddings],
            metadatas=metadatas,
        )

        return len(ids)

    def search(
        self,
        query: str,
        top_k: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        搜索相似文档

        Args:
            query: 查询文本
            top_k: 返回数量
            where: 过滤条件

        Returns:
            List[Dict]: 搜索结果
        """
        collection = self.get_or_create_collection()

        # 生成查询向量
        query_embedding = self.embedding_func([query])[0].tolist()

        # 搜索
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        # 格式化结果
        formatted_results = []
        if results and results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                formatted_results.append({
                    "id": doc_id,
                    "content": results["documents"][0][i] if results["documents"] else "",
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                })

        return formatted_results

    def delete(self, ids: List[str]):
        """删除文档"""
        collection = self.get_or_create_collection()
        collection.delete(ids=ids)

    def get_count(self) -> int:
        """获取文档数量"""
        collection = self.get_or_create_collection()
        return collection.count()

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """获取所有文档"""
        collection = self.get_or_create_collection()
        results = collection.get(include=["documents", "metadatas"])

        formatted = []
        if results and results["ids"]:
            for i, doc_id in enumerate(results["ids"]):
                formatted.append({
                    "id": doc_id,
                    "content": results["documents"][i] if results["documents"] else "",
                    "metadata": results["metadatas"][i] if results["metadatas"] else {},
                })

        return formatted

    def clear(self):
        """清空集合"""
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass


# 全局实例
_vector_store: Optional[ChromaVectorStore] = None


def get_vector_store() -> ChromaVectorStore:
    """获取向量存储实例"""
    global _vector_store
    if _vector_store is None:
        _vector_store = ChromaVectorStore()
    return _vector_store
