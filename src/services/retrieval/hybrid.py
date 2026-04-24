"""
混合检索编排模块
整合 BM25 + ChromaDB + Rerank
"""
import asyncio
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from src.core.config import settings
from src.services.retrieval.embedder import Embedder, CachedEmbedder, EmbeddingCache
from src.services.retrieval.bm25_search import BM25Search
from src.services.retrieval.chroma_store import ChromaVectorStore
from src.services.retrieval.reranker import RerankService


@dataclass
class HybridResult:
    """混合检索结果"""
    id: str
    content: str
    score: float
    rerank_score: Optional[float] = None
    source: str = "hybrid"
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class QueryRewriter:
    """Query 改写器"""

    def __init__(self, llm_client):
        self.llm = llm_client

    async def rewrite(self, query: str, context: dict = None) -> str:
        """
        改写查询

        示例:
            "这道题选什么" → "2024考研英语阅读Text2第3题解析"
        """
        prompt = f"""你是一个查询改写助手。请根据上下文信息，将用户的模糊查询改写为更精确的检索查询。

用户查询: {query}

上下文信息:
- 最近讨论的题目: {context.get('recent_topic', '无')}
- 考试类型: {context.get('exam_type', '考研')}
- 年份偏好: {context.get('year', '最近')}

请直接输出改写后的查询，不要解释。"""

        try:
            response = await self.llm.chat.completions.create(
                model=settings.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.3,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return query


class HybridRetriever:
    """混合检索器"""

    def __init__(self, llm_client=None):
        self.embedder = Embedder()
        self.bm25 = BM25Search()
        self.vector_store = ChromaVectorStore()
        self.reranker = RerankService()
        self.query_rewriter = QueryRewriter(llm_client) if llm_client else None

        # 缓存
        self.cache = EmbeddingCache()
        self.cached_embedder = CachedEmbedder(self.embedder, self.cache)

    async def initialize(self):
        """初始化所有组件"""
        await self.bm25.initialize()

    async def search(
        self,
        query: str,
        top_k: int = None,
        filters: Optional[Dict[str, Any]] = None,
        use_rerank: bool = True,
        rewrite_query: bool = False,
        context: dict = None,
    ) -> List[HybridResult]:
        """
        混合检索

        Args:
            query: 查询文本
            top_k: 返回数量
            filters: 元数据过滤条件
            use_rerank: 是否使用重排序
            rewrite_query: 是否改写查询
            context: 查询上下文（用于改写）

        Returns:
            List[HybridResult]: 检索结果
        """
        top_k = top_k or settings.retrieval_top_k

        # Query 改写
        if rewrite_query and self.query_rewriter:
            query = await self.query_rewriter.rewrite(query, context)

        # 并行执行 BM25 和向量检索
        bm25_task = self.bm25.search(query, top_k * 2)
        vector_task = self._vector_search(query, top_k * 2, filters)

        bm25_results, vector_results = await asyncio.gather(
            bm25_task,
            vector_task,
            return_exceptions=True,
        )

        # 处理异常
        if isinstance(bm25_results, Exception):
            bm25_results = []
        if isinstance(vector_results, Exception):
            vector_results = []

        # 分数融合
        combined = self._merge_results(bm25_results, vector_results, top_k * 2)

        # 重排序
        if use_rerank and combined:
            combined = await self.reranker.rerank_results(query, combined, top_k)

        # 转换结果
        results = []
        for item in combined[:top_k]:
            results.append(HybridResult(
                id=item.get("id", ""),
                content=item.get("content", ""),
                score=item.get("score", 0),
                rerank_score=item.get("rerank_score"),
                source=item.get("source", "hybrid"),
                metadata=item.get("metadata", {}),
            ))

        return results

    async def _vector_search(
        self,
        query: str,
        top_k: int,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[dict]:
        """向量检索"""
        # 使用 ChromaDB 搜索
        results = await asyncio.to_thread(
            self.vector_store.search,
            query,
            top_k,
            filters,
        )

        return [
            {
                "id": r["id"],
                "content": r["content"],
                "score": 1 - r.get("distance", 0),  # 转换距离为相似度
                "source": "vector",
                "metadata": r.get("metadata", {}),
            }
            for r in results
        ]

    def _merge_results(
        self,
        bm25_results: List[dict],
        vector_results: List[dict],
        top_k: int,
    ) -> List[dict]:
        """合并 BM25 和向量检索结果"""
        combined = {}

        # 归一化 BM25 分数
        max_bm25 = max((r["score"] for r in bm25_results), default=1.0)
        for r in bm25_results:
            normalized = r["score"] / max_bm25 if max_bm25 > 0 else 0
            combined[r["id"]] = {
                "id": r["id"],
                "content": r.get("content", ""),
                "score": normalized * settings.bm25_weight,
                "source": "bm25",
                "metadata": r.get("metadata", {}),
            }

        # 归一化向量分数并融合
        max_vector = max((r["score"] for r in vector_results), default=1.0)
        for r in vector_results:
            normalized = r["score"] / max_vector if max_vector > 0 else 0

            if r["id"] in combined:
                # 融合分数
                combined[r["id"]]["score"] += normalized * settings.vector_weight
                combined[r["id"]]["source"] = "hybrid"
                # 使用向量检索的内容（通常更完整）
                if r.get("content"):
                    combined[r["id"]]["content"] = r["content"]
            else:
                combined[r["id"]] = {
                    "id": r["id"],
                    "content": r.get("content", ""),
                    "score": normalized * settings.vector_weight,
                    "source": "vector",
                    "metadata": r.get("metadata", {}),
                }

        # 排序
        sorted_results = sorted(
            combined.values(),
            key=lambda x: x["score"],
            reverse=True,
        )[:top_k]

        return sorted_results

    async def add_documents(
        self,
        documents: List[str],
        doc_ids: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
    ):
        """
        添加文档到索引

        Args:
            documents: 文档内容列表
            doc_ids: 文档 ID 列表
            metadata: 元数据列表
        """
        # 添加到 ChromaDB
        await asyncio.to_thread(
            self.vector_store.add_documents,
            doc_ids,
            documents,
            metadata,
        )

        # 添加到 BM25 索引
        await self.bm25.add_documents(documents, doc_ids)

    def get_document_count(self) -> int:
        """获取文档数量"""
        return self.vector_store.get_count()


# 便捷函数
async def get_retriever() -> HybridRetriever:
    """获取检索器实例"""
    retriever = HybridRetriever()
    await retriever.initialize()
    return retriever
