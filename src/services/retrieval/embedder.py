"""
Embedding 模块
使用 ChromaDB 内置 Embedding（轻量级方案）
"""
import asyncio
from typing import List, Optional

from tenacity import retry, stop_after_attempt, wait_exponential

from src.core.config import settings
from src.core.exceptions import LLMError


class Embedder:
    """Embedding 生成器 - 使用 ChromaDB 内置功能"""

    def __init__(self):
        self.model = settings.embedding_model
        self.dim = settings.embedding_dim
        self.batch_size = settings.embedding_batch_size
        self._embedding_func = None

    def _load_embedding_func(self):
        """延迟加载 Embedding 函数"""
        if self._embedding_func is None:
            try:
                import chromadb
                from chromadb.utils import embedding_functions

                # 使用默认的 all-MiniLM-L6-v2 模型
                self._embedding_func = embedding_functions.DefaultEmbeddingFunction()
                print("Embedding 模型加载完成 (all-MiniLM-L6-v2)")
            except Exception as e:
                print(f"警告: Embedding 加载失败: {e}")
                return None
        return self._embedding_func

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def embed(
        self,
        texts: List[str],
    ) -> List[List[float]]:
        """
        生成文本向量

        Args:
            texts: 文本列表

        Returns:
            List[List[float]]: 向量列表
        """
        if not texts:
            return []

        embedding_func = self._load_embedding_func()
        if embedding_func is None:
            raise LLMError("Embedding 函数未加载")

        def _encode():
            result = embedding_func(texts)
            return [r.tolist() for r in result]

        try:
            result = await asyncio.to_thread(_encode)
            return result
        except Exception as e:
            raise LLMError(f"Embedding 生成失败: {str(e)}")

    async def embed_single(self, text: str) -> List[float]:
        """生成单个文本的向量"""
        embeddings = await self.embed([text])
        return embeddings[0] if embeddings else []

    async def embed_batch(
        self,
        texts: List[str],
        batch_size: Optional[int] = None,
    ) -> List[List[float]]:
        """
        批量生成向量（自动分批）

        Args:
            texts: 文本列表
            batch_size: 批次大小，默认使用配置值

        Returns:
            List[List[float]]: 向量列表
        """
        if not texts:
            return []

        batch_size = batch_size or self.batch_size
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            embeddings = await self.embed(batch)
            all_embeddings.extend(embeddings)

        return all_embeddings

    def similarity(
        self,
        vec1: List[float],
        vec2: List[float],
    ) -> float:
        """计算余弦相似度"""
        import numpy as np

        v1 = np.array(vec1)
        v2 = np.array(vec2)

        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(np.dot(v1, v2) / (norm1 * norm2))


class EmbeddingCache:
    """Embedding 缓存"""

    def __init__(self, redis_client=None):
        self.redis = redis_client
        self._local_cache: dict = {}
        self.ttl = settings.embedding_cache_ttl

    def _cache_key(self, text: str) -> str:
        """生成缓存键"""
        import hashlib
        return f"emb:{hashlib.md5(text.encode()).hexdigest()}"

    async def get(self, text: str) -> Optional[List[float]]:
        """获取缓存的向量"""
        key = self._cache_key(text)

        # 先查本地缓存
        if key in self._local_cache:
            return self._local_cache[key]

        # 再查 Redis
        if self.redis:
            import json
            cached = await self.redis.get(key)
            if cached:
                embedding = json.loads(cached)
                self._local_cache[key] = embedding
                return embedding

        return None

    async def set(self, text: str, embedding: List[float]):
        """设置缓存"""
        key = self._cache_key(text)
        self._local_cache[key] = embedding

        if self.redis:
            import json
            await self.redis.setex(key, self.ttl, json.dumps(embedding))


class CachedEmbedder:
    """带缓存的 Embedder"""

    def __init__(self, embedder: Embedder, cache: EmbeddingCache):
        self.embedder = embedder
        self.cache = cache

    async def embed(self, texts: List[str]) -> List[List[float]]:
        """生成向量（带缓存）"""
        results = []
        uncached_texts = []
        uncached_indices = []

        # 查缓存
        for i, text in enumerate(texts):
            cached = await self.cache.get(text)
            if cached:
                results.append(cached)
            else:
                results.append(None)
                uncached_texts.append(text)
                uncached_indices.append(i)

        # 生成未缓存的向量
        if uncached_texts:
            new_embeddings = await self.embedder.embed(uncached_texts)

            # 更新缓存和结果
            for idx, text, embedding in zip(
                uncached_indices,
                uncached_texts,
                new_embeddings,
            ):
                results[idx] = embedding
                await self.cache.set(text, embedding)

        return results
