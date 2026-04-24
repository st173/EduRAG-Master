"""
重排序模块
使用 BGE-Reranker-v2-m3 进行精排
"""
import asyncio
from typing import List, Tuple, Optional

from src.core.config import settings


class Reranker:
    """重排序器"""

    def __init__(self):
        self._model = None
        self._tokenizer = None

    def _load_model(self):
        """延迟加载模型"""
        if self._model is None:
            try:
                from transformers import AutoModelForSequenceClassification, AutoTokenizer
                import torch

                model_name = "BAAI/bge-reranker-v2-m3"
                self._tokenizer = AutoTokenizer.from_pretrained(model_name)
                self._model = AutoModelForSequenceClassification.from_pretrained(model_name)
                self._model.eval()

            except ImportError:
                # 如果 transformers 未安装，使用简单的相似度重排序
                pass

        return self._model, self._tokenizer

    async def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: Optional[int] = None,
    ) -> List[Tuple[int, float]]:
        """
        重排序

        Args:
            query: 查询文本
            documents: 文档列表
            top_k: 返回数量

        Returns:
            List[Tuple[int, float]]: (原始索引, 分数) 列表
        """
        if not documents:
            return []

        top_k = top_k or settings.rerank_top_k

        model, tokenizer = self._load_model()

        if model is None:
            # 回退：使用原始顺序
            return [(i, 1.0 - i * 0.1) for i in range(min(top_k, len(documents)))]

        # 准备输入
        pairs = [[query, doc] for doc in documents]

        # 推理
        def _score():
            import torch

            with torch.no_grad():
                inputs = tokenizer(
                    pairs,
                    padding=True,
                    truncation=True,
                    return_tensors="pt",
                    max_length=512,
                )
                scores = model(**inputs).logits.squeeze(-1)
                return torch.softmax(scores, dim=0).tolist()

        scores = await asyncio.to_thread(_score)

        # 排序
        indexed_scores = list(enumerate(scores))
        indexed_scores.sort(key=lambda x: x[1], reverse=True)

        return indexed_scores[:top_k]


class CrossEncoderReranker:
    """Cross-Encoder 重排序器（简化版）"""

    def __init__(self):
        self._model = None

    def _load_model(self):
        """延迟加载模型"""
        if self._model is None:
            try:
                from sentence_transformers import CrossEncoder
                self._model = CrossEncoder("BAAI/bge-reranker-base")
            except ImportError:
                pass
        return self._model

    async def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: Optional[int] = None,
    ) -> List[Tuple[int, float]]:
        """重排序"""
        if not documents:
            return []

        top_k = top_k or settings.rerank_top_k
        model = self._load_model()

        if model is None:
            return [(i, 1.0) for i in range(min(top_k, len(documents)))]

        # 构建输入对
        pairs = [[query, doc] for doc in documents]

        # 预测分数
        def _predict():
            return model.predict(pairs)

        scores = await asyncio.to_thread(_predict)

        # 排序
        indexed_scores = list(enumerate(scores))
        indexed_scores.sort(key=lambda x: x[1], reverse=True)

        return indexed_scores[:top_k]


class RerankService:
    """重排序服务"""

    def __init__(self):
        self.reranker = Reranker()

    async def rerank_results(
        self,
        query: str,
        results: List[dict],
        top_k: Optional[int] = None,
    ) -> List[dict]:
        """
        对检索结果进行重排序

        Args:
            query: 查询文本
            results: 检索结果列表
            top_k: 返回数量

        Returns:
            List[dict]: 重排序后的结果
        """
        if not results:
            return []

        top_k = top_k or settings.rerank_top_k

        # 提取文档内容
        documents = [r.get("content", "") for r in results]

        # 重排序
        reranked = await self.reranker.rerank(query, documents, top_k)

        # 重新组织结果
        reranked_results = []
        for idx, score in reranked:
            result = results[idx].copy()
            result["rerank_score"] = score
            reranked_results.append(result)

        return reranked_results
