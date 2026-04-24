"""
检索模块测试
"""
import pytest
import pytest_asyncio

from src.services.retrieval.embedder import Embedder
from src.services.retrieval.bm25_search import BM25Index, BM25Search
from src.services.retrieval.hybrid import HybridRetriever, HybridResult
from src.services.retrieval.reranker import RerankService, Reranker


class TestBM25Index:
    """BM25 索引测试"""

    def test_tokenize(self):
        """测试分词"""
        index = BM25Index()
        tokens = index.tokenize("这是一个测试句子")

        assert isinstance(tokens, list)
        assert len(tokens) > 0

    def test_build_index(self):
        """测试构建索引"""
        index = BM25Index()
        documents = [
            "Python是一种编程语言",
            "机器学习是人工智能的分支",
            "RAG是检索增强生成技术",
        ]
        doc_ids = ["doc1", "doc2", "doc3"]

        index.build_index(documents, doc_ids)

        assert len(index._corpus) == 3
        assert len(index._doc_ids) == 3
        assert index._bm25 is not None

    def test_search(self):
        """测试搜索"""
        index = BM25Index()
        documents = [
            "Python是一种编程语言",
            "机器学习是人工智能的分支",
            "RAG是检索增强生成技术",
        ]
        doc_ids = ["doc1", "doc2", "doc3"]

        index.build_index(documents, doc_ids)
        results = index.search("Python编程", top_k=2)

        assert len(results) <= 2
        assert all(isinstance(r, tuple) for r in results)
        # Python 相关文档应该排在前面
        assert results[0][0] == "doc1"


class TestBM25Search:
    """BM25 搜索服务测试"""

    @pytest_asyncio.fixture
    async def bm25_search(self):
        """创建 BM25Search 实例"""
        search = BM25Search()
        await search.initialize()
        return search

    @pytest.mark.asyncio
    async def test_initialize(self, bm25_search):
        """测试初始化"""
        assert bm25_search is not None
        assert bm25_search.index is not None

    @pytest.mark.asyncio
    async def test_add_and_search(self, bm25_search):
        """测试添加文档和搜索"""
        documents = [
            "考研英语阅读理解解题技巧",
            "雅思听力高分方法",
            "托福口语备考指南",
        ]
        doc_ids = ["doc1", "doc2", "doc3"]

        await bm25_search.add_documents(documents, doc_ids)

        results = await bm25_search.search("考研英语", top_k=2)

        assert len(results) <= 2
        if results:
            assert "id" in results[0]
            assert "score" in results[0]
            assert "content" in results[0]


class TestEmbedder:
    """Embedder 测试"""

    @pytest.mark.asyncio
    async def test_embed_single(self, mock_settings):
        """测试单个文本向量化"""
        # 跳过实际 API 调用
        pytest.skip("需要实际 API 连接")


class TestHybridRetriever:
    """混合检索测试"""

    @pytest.mark.asyncio
    async def test_merge_results(self):
        """测试结果合并"""
        retriever = HybridRetriever()

        bm25_results = [
            {"id": "1", "score": 0.8, "content": "文档1"},
            {"id": "2", "score": 0.6, "content": "文档2"},
        ]

        vector_results = [
            {"id": "1", "score": 0.9, "content": "文档1", "metadata": {}},
            {"id": "3", "score": 0.7, "content": "文档3", "metadata": {}},
        ]

        merged = retriever._merge_results(bm25_results, vector_results, 10)

        assert len(merged) == 3
        # ID 为 1 的文档应该有融合分数
        doc1 = next(d for d in merged if d["id"] == "1")
        assert doc1["source"] == "hybrid"

    def test_merge_results_with_weights(self):
        """测试权重融合"""
        retriever = HybridRetriever()

        bm25_results = [
            {"id": "1", "score": 1.0, "content": "文档1"},
        ]
        vector_results = [
            {"id": "1", "score": 1.0, "content": "文档1", "metadata": {}},
        ]

        merged = retriever._merge_results(bm25_results, vector_results, 10)

        # 融合分数 = BM25分数*0.3 + Vector分数*0.7
        doc1 = merged[0]
        expected_score = 0.3 + 0.7  # 归一化后各为1.0
        assert abs(doc1["score"] - expected_score) < 0.01


class TestHybridResult:
    """混合检索结果测试"""

    def test_create_result(self):
        """测试创建结果"""
        result = HybridResult(
            id="test_id",
            content="测试内容",
            score=0.85,
            rerank_score=0.92,
            source="hybrid",
            metadata={"title": "测试文档"},
        )

        assert result.id == "test_id"
        assert result.content == "测试内容"
        assert result.score == 0.85
        assert result.rerank_score == 0.92
        assert result.source == "hybrid"
        assert result.metadata["title"] == "测试文档"

    def test_default_metadata(self):
        """测试默认元数据"""
        result = HybridResult(
            id="test_id",
            content="测试内容",
            score=0.85,
        )

        assert result.metadata == {}


class TestRerankService:
    """重排序服务测试"""

    @pytest.fixture
    def reranker(self):
        """创建重排序实例"""
        return RerankService()

    @pytest.mark.asyncio
    async def test_rerank_empty(self, reranker):
        """测试空结果重排序"""
        results = await reranker.rerank_results("query", [], top_k=5)
        assert results == []

    @pytest.mark.asyncio
    async def test_rerank_results(self, reranker):
        """测试结果重排序"""
        # 跳过需要网络连接的模型加载测试
        pytest.skip("需要下载模型，跳过网络依赖测试")


class TestQueryRewriter:
    """Query 改写测试"""

    @pytest.mark.asyncio
    async def test_rewrite(self):
        """测试查询改写"""
        # 跳过实际 API 调用
        pytest.skip("需要实际 API 连接")
