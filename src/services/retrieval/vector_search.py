"""
向量检索模块
使用 Milvus 进行向量检索
"""
import asyncio
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from src.core.config import settings
from src.core.exceptions import VectorSearchError


@dataclass
class SearchResult:
    """检索结果"""
    id: str
    score: float
    content: str
    metadata: Dict[str, Any]


class MilvusClient:
    """Milvus 客户端"""

    def __init__(self):
        self._client = None
        self._collection = None
        self.collection_name = settings.milvus_collection
        self.dim = settings.embedding_dim

    def _connect(self):
        """连接 Milvus"""
        if self._client is None:
            try:
                from pymilvus import MilvusClient as _MilvusClient

                connection_args = {
                    "uri": f"http://{settings.milvus_host}:{settings.milvus_port}",
                }

                if settings.milvus_user and settings.milvus_password:
                    connection_args["user"] = settings.milvus_user
                    connection_args["password"] = settings.milvus_password

                self._client = _MilvusClient(**connection_args)

            except Exception as e:
                raise VectorSearchError(f"Milvus 连接失败: {str(e)}")

        return self._client

    def create_collection(self):
        """创建集合"""
        client = self._connect()

        if client.has_collection(self.collection_name):
            return

        client.create_collection(
            collection_name=self.collection_name,
            dimension=self.dim,
            metric_type="COSINE",
            auto_id=False,
        )

    def insert(
        self,
        ids: List[str],
        vectors: List[List[float]],
        metadata: Optional[List[Dict[str, Any]]] = None,
    ):
        """
        插入向量

        Args:
            ids: 向量 ID 列表
            vectors: 向量列表
            metadata: 元数据列表
        """
        client = self._connect()

        data = []
        for i, (id_, vector) in enumerate(zip(ids, vectors)):
            item = {
                "id": id_,
                "vector": vector,
            }
            if metadata and i < len(metadata):
                item.update(metadata[i])
            data.append(item)

        client.insert(
            collection_name=self.collection_name,
            data=data,
        )

    def search(
        self,
        vector: List[float],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
    ) -> List[SearchResult]:
        """
        向量检索

        Args:
            vector: 查询向量
            top_k: 返回数量
            filter_expr: 过滤表达式

        Returns:
            List[SearchResult]: 检索结果
        """
        client = self._connect()

        search_args = {
            "collection_name": self.collection_name,
            "data": [vector],
            "limit": top_k,
            "output_fields": ["content", "document_id", "page_number"],
        }

        if filter_expr:
            search_args["filter"] = filter_expr

        try:
            results = client.search(**search_args)

            search_results = []
            for hits in results:
                for hit in hits:
                    search_results.append(SearchResult(
                        id=str(hit["id"]),
                        score=float(hit["distance"]),
                        content=hit.get("entity", {}).get("content", ""),
                        metadata={
                            "document_id": hit.get("entity", {}).get("document_id"),
                            "page_number": hit.get("entity", {}).get("page_number"),
                        },
                    ))

            return search_results

        except Exception as e:
            raise VectorSearchError(f"向量检索失败: {str(e)}")

    def delete(self, ids: List[str]):
        """删除向量"""
        client = self._connect()
        client.delete(
            collection_name=self.collection_name,
            ids=ids,
        )

    def get_collection_stats(self) -> dict:
        """获取集合统计信息"""
        client = self._connect()
        stats = client.get_collection_stats(self.collection_name)
        return stats


class VectorSearch:
    """向量检索服务"""

    def __init__(self):
        self.client = MilvusClient()

    async def initialize(self):
        """初始化（创建集合）"""
        await asyncio.to_thread(self.client.create_collection)

    async def search(
        self,
        query_vector: List[float],
        top_k: int = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """
        向量检索

        Args:
            query_vector: 查询向量
            top_k: 返回数量
            filters: 元数据过滤条件

        Returns:
            List[SearchResult]: 检索结果
        """
        top_k = top_k or settings.retrieval_top_k

        # 构建过滤表达式
        filter_expr = None
        if filters:
            conditions = []
            for key, value in filters.items():
                if isinstance(value, str):
                    conditions.append(f'{key} == "{value}"')
                elif isinstance(value, (int, float)):
                    conditions.append(f"{key} == {value}")
                elif isinstance(value, list):
                    # IN 查询
                    values = ", ".join(f'"{v}"' if isinstance(v, str) else str(v) for v in value)
                    conditions.append(f"{key} in [{values}]")

            if conditions:
                filter_expr = " and ".join(conditions)

        return await asyncio.to_thread(
            self.client.search,
            query_vector,
            top_k,
            filter_expr,
        )

    async def insert(
        self,
        ids: List[str],
        vectors: List[List[float]],
        metadata: Optional[List[Dict[str, Any]]] = None,
    ):
        """插入向量"""
        await asyncio.to_thread(
            self.client.insert,
            ids,
            vectors,
            metadata,
        )

    async def delete(self, ids: List[str]):
        """删除向量"""
        await asyncio.to_thread(self.client.delete, ids)

    async def hybrid_search(
        self,
        query_vector: List[float],
        bm25_results: List[dict],
        top_k: int = None,
    ) -> List[SearchResult]:
        """
        混合检索（向量 + BM25）

        Args:
            query_vector: 查询向量
            bm25_results: BM25 检索结果
            top_k: 返回数量

        Returns:
            List[SearchResult]: 混合检索结果
        """
        top_k = top_k or settings.retrieval_top_k

        # 向量检索
        vector_results = await self.search(query_vector, top_k * 2)

        # 分数融合
        combined = {}

        # 向量结果
        for result in vector_results:
            combined[result.id] = {
                "score": result.score * settings.vector_weight,
                "content": result.content,
                "metadata": result.metadata,
            }

        # BM25 结果
        max_bm25_score = max((r["score"] for r in bm25_results), default=1.0)
        for result in bm25_results:
            doc_id = result["id"]
            normalized_score = result["score"] / max_bm25_score if max_bm25_score > 0 else 0

            if doc_id in combined:
                combined[doc_id]["score"] += normalized_score * settings.bm25_weight
            else:
                combined[doc_id] = {
                    "score": normalized_score * settings.bm25_weight,
                    "content": result.get("content", ""),
                    "metadata": {},
                }

        # 排序
        sorted_results = sorted(
            combined.items(),
            key=lambda x: x[1]["score"],
            reverse=True,
        )[:top_k]

        return [
            SearchResult(
                id=doc_id,
                score=data["score"],
                content=data["content"],
                metadata=data["metadata"],
            )
            for doc_id, data in sorted_results
        ]
