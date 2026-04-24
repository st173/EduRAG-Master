"""
BM25 检索模块
使用 jieba 分词 + rank_bm25
"""
import asyncio
import json
import pickle
from pathlib import Path
from typing import List, Optional, Tuple

from src.core.config import settings


class BM25Index:
    """BM25 索引"""

    def __init__(self):
        self._jieba = None
        self._bm25 = None
        self._corpus: List[str] = []
        self._doc_ids: List[str] = []
        self._tokenized_corpus: List[List[str]] = []

    def _get_jieba(self):
        """延迟加载 jieba"""
        if self._jieba is None:
            import jieba
            # 加载自定义词典（如果有）
            dict_path = Path("data/custom_dict.txt")
            if dict_path.exists():
                jieba.load_userdict(str(dict_path))
            self._jieba = jieba
        return self._jieba

    def tokenize(self, text: str) -> List[str]:
        """分词"""
        jieba = self._get_jieba()
        # 精确模式分词
        return list(jieba.cut(text))

    def build_index(
        self,
        documents: List[str],
        doc_ids: List[str],
    ):
        """
        构建 BM25 索引

        Args:
            documents: 文档列表
            doc_ids: 文档 ID 列表
        """
        from rank_bm25 import BM25Okapi

        self._corpus = documents
        self._doc_ids = doc_ids

        # 分词
        self._tokenized_corpus = [self.tokenize(doc) for doc in documents]

        # 构建 BM25 索引
        self._bm25 = BM25Okapi(self._tokenized_corpus)

    def search(
        self,
        query: str,
        top_k: int = 10,
    ) -> List[Tuple[str, float]]:
        """
        搜索

        Args:
            query: 查询文本
            top_k: 返回数量

        Returns:
            List[Tuple[str, float]]: (doc_id, score) 列表
        """
        if not self._bm25:
            return []

        # 分词
        tokenized_query = self.tokenize(query)

        # 获取分数
        scores = self._bm25.get_scores(tokenized_query)

        # 排序
        top_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )[:top_k]

        return [
            (self._doc_ids[i], float(scores[i]))
            for i in top_indices
            if scores[i] > 0
        ]

    def get_document(self, doc_id: str) -> Optional[str]:
        """根据 ID 获取文档"""
        try:
            idx = self._doc_ids.index(doc_id)
            return self._corpus[idx]
        except ValueError:
            return None

    def save(self, path: str):
        """保存索引"""
        data = {
            "corpus": self._corpus,
            "doc_ids": self._doc_ids,
            "tokenized_corpus": self._tokenized_corpus,
        }
        with open(path, "wb") as f:
            pickle.dump(data, f)

    def load(self, path: str) -> bool:
        """加载索引"""
        if not Path(path).exists():
            return False

        try:
            with open(path, "rb") as f:
                data = pickle.load(f)

            self._corpus = data["corpus"]
            self._doc_ids = data["doc_ids"]
            self._tokenized_corpus = data["tokenized_corpus"]

            # 重建 BM25
            from rank_bm25 import BM25Okapi
            self._bm25 = BM25Okapi(self._tokenized_corpus)

            return True
        except Exception:
            return False

    def add_documents(
        self,
        documents: List[str],
        doc_ids: List[str],
    ):
        """增量添加文档"""
        # 分词
        new_tokenized = [self.tokenize(doc) for doc in documents]

        # 追加
        self._corpus.extend(documents)
        self._doc_ids.extend(doc_ids)
        self._tokenized_corpus.extend(new_tokenized)

        # 重建索引
        from rank_bm25 import BM25Okapi
        self._bm25 = BM25Okapi(self._tokenized_corpus)

    def remove_documents(self, doc_ids: List[str]):
        """删除文档"""
        indices_to_remove = []
        for doc_id in doc_ids:
            try:
                idx = self._doc_ids.index(doc_id)
                indices_to_remove.append(idx)
            except ValueError:
                pass

        # 从后往前删除
        for idx in sorted(indices_to_remove, reverse=True):
            del self._corpus[idx]
            del self._doc_ids[idx]
            del self._tokenized_corpus[idx]

        # 重建索引
        if self._corpus:
            from rank_bm25 import BM25Okapi
            self._bm25 = BM25Okapi(self._tokenized_corpus)
        else:
            self._bm25 = None


class BM25Search:
    """BM25 检索服务"""

    def __init__(self, index_path: str = "data/bm25_index.pkl"):
        self.index_path = index_path
        self.index = BM25Index()

    async def initialize(self):
        """初始化（加载索引）"""
        await asyncio.to_thread(self.index.load, self.index_path)

    async def search(
        self,
        query: str,
        top_k: int = None,
    ) -> List[dict]:
        """
        搜索

        Args:
            query: 查询文本
            top_k: 返回数量

        Returns:
            List[dict]: [{"id": "...", "score": 0.5, "content": "..."}, ...]
        """
        top_k = top_k or settings.retrieval_top_k

        results = await asyncio.to_thread(
            self.index.search,
            query,
            top_k,
        )

        return [
            {
                "id": doc_id,
                "score": score,
                "content": self.index.get_document(doc_id),
            }
            for doc_id, score in results
        ]

    async def add_documents(
        self,
        documents: List[str],
        doc_ids: List[str],
    ):
        """添加文档"""
        await asyncio.to_thread(
            self.index.add_documents,
            documents,
            doc_ids,
        )
        await asyncio.to_thread(self.index.save, self.index_path)

    async def rebuild_index(
        self,
        documents: List[str],
        doc_ids: List[str],
    ):
        """重建索引"""
        await asyncio.to_thread(
            self.index.build_index,
            documents,
            doc_ids,
        )
        await asyncio.to_thread(self.index.save, self.index_path)
