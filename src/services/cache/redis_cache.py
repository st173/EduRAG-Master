"""
Redis 缓存服务
多级缓存、限流、Embedding 缓存
支持 Redis 不可用时的优雅降级
"""
import json
import time
from typing import Optional, Any, Dict, List

from src.core.config import settings
from src.core.exceptions import RateLimitError

# Redis 可选导入
_redis_available = True
try:
    import redis.asyncio as redis
except ImportError:
    _redis_available = False


class RedisCache:
    """Redis 缓存客户端（支持降级）"""

    def __init__(self):
        self._client: Optional[Any] = None
        self._available = False
        self._local_cache: Dict[str, Any] = {}  # 本地缓存降级
        self._checked = False

    async def _ensure_client(self) -> bool:
        """确保客户端可用"""
        if self._checked:
            return self._available

        if not _redis_available:
            self._available = False
            self._checked = True
            return False

        if self._client is None:
            try:
                self._client = redis.Redis(
                    host=settings.redis_host,
                    port=settings.redis_port,
                    db=settings.redis_db,
                    password=settings.redis_password,
                    decode_responses=True,
                )
                # 测试连接
                await self._client.ping()
                self._available = True
            except Exception as e:
                print(f"[Warning] Redis unavailable: {e}, using local cache")
                self._available = False
                self._client = None

        self._checked = True
        return self._available

    async def close(self):
        """关闭连接"""
        if self._client:
            try:
                await self._client.close()
            except Exception:
                pass
            self._client = None

    async def get(self, key: str) -> Optional[str]:
        """获取缓存"""
        if not await self._ensure_client():
            return self._local_cache.get(key)

        try:
            if self._client:
                return await self._client.get(key)
        except Exception:
            pass
        return None

    async def set(self, key: str, value: str, ttl: Optional[int] = None):
        """设置缓存"""
        if not await self._ensure_client():
            self._local_cache[key] = value
            return

        try:
            if self._client:
                if ttl:
                    await self._client.setex(key, ttl, value)
                else:
                    await self._client.set(key, value)
        except Exception:
            self._local_cache[key] = value

    async def delete(self, key: str):
        """删除缓存"""
        if key in self._local_cache:
            del self._local_cache[key]

        if await self._ensure_client() and self._client:
            try:
                await self._client.delete(key)
            except Exception:
                pass

    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        if key in self._local_cache:
            return True

        if await self._ensure_client() and self._client:
            try:
                return await self._client.exists(key) > 0
            except Exception:
                pass
        return False

    async def get_json(self, key: str) -> Optional[Any]:
        """获取 JSON 缓存"""
        value = await self.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                pass
        return None

    async def set_json(self, key: str, value: Any, ttl: Optional[int] = None):
        """设置 JSON 缓存"""
        await self.set(key, json.dumps(value, ensure_ascii=False), ttl)


class CacheService:
    """缓存服务"""

    def __init__(self, redis_cache: RedisCache):
        self.redis = redis_cache
        self._local_cache: Dict[str, Any] = {}
        self.default_ttl = settings.cache_ttl

    def _local_key(self, key: str) -> str:
        return f"local:{key}"

    async def get(self, key: str, use_local: bool = True) -> Optional[Any]:
        """获取缓存"""
        if use_local:
            local_key = self._local_key(key)
            if local_key in self._local_cache:
                return self._local_cache[local_key]

        value = await self.redis.get_json(key)
        if value and use_local:
            self._local_cache[self._local_key(key)] = value

        return value

    async def set(self, key: str, value: Any, ttl: Optional[int] = None, use_local: bool = True):
        """设置缓存"""
        ttl = ttl or self.default_ttl
        await self.redis.set_json(key, value, ttl)

        if use_local:
            self._local_cache[self._local_key(key)] = value

    async def delete(self, key: str):
        """删除缓存"""
        await self.redis.delete(key)
        local_key = self._local_key(key)
        if local_key in self._local_cache:
            del self._local_cache[local_key]

    async def get_or_set(self, key: str, factory, ttl: Optional[int] = None) -> Any:
        """获取或设置缓存"""
        value = await self.get(key)
        if value is not None:
            return value

        value = await factory()
        await self.set(key, value, ttl)
        return value


class RateLimiter:
    """限流器（简化版，无Redis时始终允许）"""

    def __init__(self, redis_cache: RedisCache):
        self.redis = redis_cache

    async def is_allowed(self, key: str, max_requests: int, window: int) -> bool:
        """检查是否允许请求"""
        if not await self.redis._ensure_client():
            return True  # 无Redis时始终允许

        try:
            client = self.redis._client
            if not client:
                return True

            current_time = time.time()
            window_start = current_time - window

            async with client.pipeline() as pipe:
                await pipe.zremrangebyscore(key, 0, window_start)
                await pipe.zcard(key)
                await pipe.zadd(key, {str(current_time): current_time})
                await pipe.expire(key, window)
                results = await pipe.execute()

            current_count = results[1]
            return current_count < max_requests
        except Exception:
            return True  # 出错时允许

    async def check_rate_limit(self, user_id: int, is_vip: bool = False):
        """检查限流"""
        key = f"rate_limit:{user_id}"
        max_requests = settings.vip_rate_limit_requests if is_vip else settings.rate_limit_requests

        allowed = await self.is_allowed(key, max_requests, settings.rate_limit_window)
        if not allowed:
            raise RateLimitError(retry_after=settings.rate_limit_window)


class HotQuestionCache:
    """热门问题缓存"""

    def __init__(self, redis_cache: RedisCache):
        self.redis = redis_cache
        self.prefix = "hot_questions"
        self._local_rank: Dict[str, int] = {}

    async def get_answer(self, question: str) -> Optional[str]:
        """获取热门问题的缓存答案"""
        import hashlib
        key = f"{self.prefix}:{hashlib.md5(question.encode()).hexdigest()}"
        return await self.redis.get(key)

    async def set_answer(self, question: str, answer: str, ttl: int = 3600):
        """缓存热门问题答案"""
        import hashlib
        key = f"{self.prefix}:{hashlib.md5(question.encode()).hexdigest()}"
        await self.redis.set(key, answer, ttl)

    async def increment_score(self, question: str):
        """增加问题热度"""
        if question in self._local_rank:
            self._local_rank[question] += 1
        else:
            self._local_rank[question] = 1

        if await self.redis._ensure_client() and self.redis._client:
            try:
                await self.redis._client.zincrby("hot_questions_rank", 1, question)
            except Exception:
                pass

    async def get_top_questions(self, limit: int = 10) -> List[str]:
        """获取热门问题列表"""
        # 优先从本地获取
        if self._local_rank:
            sorted_questions = sorted(
                self._local_rank.items(),
                key=lambda x: x[1],
                reverse=True
            )
            return [q for q, _ in sorted_questions[:limit]]

        # 尝试从 Redis 获取
        if await self.redis._ensure_client() and self.redis._client:
            try:
                results = await self.redis._client.zrevrange("hot_questions_rank", 0, limit - 1)
                return results
            except Exception:
                pass

        return []


# 全局缓存实例
_cache: Optional[RedisCache] = None


async def get_cache() -> RedisCache:
    """获取缓存实例"""
    global _cache
    if _cache is None:
        _cache = RedisCache()
    return _cache


async def get_cache_service() -> CacheService:
    """获取缓存服务"""
    redis_cache = await get_cache()
    return CacheService(redis_cache)


async def get_rate_limiter() -> RateLimiter:
    """获取限流器"""
    redis_cache = await get_cache()
    return RateLimiter(redis_cache)
