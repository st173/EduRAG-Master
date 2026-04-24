"""
缓存和限流测试
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from src.services.cache.redis_cache import (
    RedisCache,
    CacheService,
    RateLimiter,
    HotQuestionCache,
)
from src.core.exceptions import RateLimitError


class TestRedisCache:
    """Redis 缓存测试"""

    @pytest.fixture
    def mock_redis_client(self):
        """模拟 Redis 客户端"""
        mock = MagicMock()
        mock.get = AsyncMock(return_value=None)
        mock.set = AsyncMock()
        mock.setex = AsyncMock()
        mock.delete = AsyncMock()
        mock.exists = AsyncMock(return_value=0)
        return mock

    @pytest.fixture
    def redis_cache(self, mock_redis_client):
        """创建 RedisCache 实例"""
        cache = RedisCache()
        cache._client = mock_redis_client
        return cache

    @pytest.mark.asyncio
    async def test_get(self, redis_cache):
        """测试获取缓存"""
        redis_cache._client.get = AsyncMock(return_value="test_value")
        result = await redis_cache.get("test_key")
        assert result == "test_value"

    @pytest.mark.asyncio
    async def test_get_not_found(self, redis_cache):
        """测试获取不存在的缓存"""
        redis_cache._client.get = AsyncMock(return_value=None)
        result = await redis_cache.get("nonexistent")
        assert result is None

    @pytest.mark.asyncio
    async def test_set(self, redis_cache):
        """测试设置缓存"""
        await redis_cache.set("test_key", "test_value", ttl=3600)
        redis_cache._client.setex.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_json(self, redis_cache):
        """测试设置 JSON 缓存"""
        import json
        await redis_cache.set_json("test_key", {"data": "test"})
        redis_cache._client.set.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_json(self, redis_cache):
        """测试获取 JSON 缓存"""
        redis_cache._client.get = AsyncMock(return_value='{"data": "test"}')
        result = await redis_cache.get_json("test_key")
        assert result == {"data": "test"}

    @pytest.mark.asyncio
    async def test_delete(self, redis_cache):
        """测试删除缓存"""
        await redis_cache.delete("test_key")
        redis_cache._client.delete.assert_called_once()


class TestCacheService:
    """缓存服务测试"""

    @pytest.fixture
    def cache_service(self):
        """创建缓存服务"""
        mock_redis = MagicMock()
        mock_redis.get_json = AsyncMock(return_value=None)
        mock_redis.set_json = AsyncMock()
        mock_redis.delete = AsyncMock()
        return CacheService(mock_redis)

    @pytest.mark.asyncio
    async def test_get_from_local_cache(self, cache_service):
        """测试从本地缓存获取"""
        cache_service._local_cache["local:test_key"] = "cached_value"
        result = await cache_service.get("test_key")
        assert result == "cached_value"

    @pytest.mark.asyncio
    async def test_set_cache(self, cache_service):
        """测试设置缓存"""
        await cache_service.set("test_key", "test_value", ttl=3600)
        assert cache_service._local_cache.get("local:test_key") == "test_value"

    @pytest.mark.asyncio
    async def test_delete_cache(self, cache_service):
        """测试删除缓存"""
        cache_service._local_cache["local:test_key"] = "cached_value"
        await cache_service.delete("test_key")
        assert "local:test_key" not in cache_service._local_cache


class TestRateLimiter:
    """限流器测试"""

    @pytest.fixture
    def mock_redis(self):
        """模拟 Redis"""
        mock = MagicMock()
        mock.get_client = AsyncMock()
        return mock

    @pytest.fixture
    def rate_limiter(self, mock_redis):
        """创建限流器"""
        return RateLimiter(mock_redis)

    @pytest.mark.asyncio
    async def test_is_allowed_first_request(self, rate_limiter):
        """测试首次请求允许"""
        mock_client = MagicMock()
        mock_pipeline = AsyncMock()
        mock_pipeline.__aenter__ = AsyncMock(return_value=mock_pipeline)
        mock_pipeline.__aexit__ = AsyncMock()
        mock_pipeline.zremrangebyscore = AsyncMock()
        mock_pipeline.zcard = AsyncMock()
        mock_pipeline.zadd = AsyncMock()
        mock_pipeline.expire = AsyncMock()
        mock_pipeline.execute = AsyncMock(return_value=[None, 0, None, None])

        rate_limiter.redis.get_client = AsyncMock(return_value=mock_client)
        mock_client.pipeline = MagicMock(return_value=mock_pipeline)

        result = await rate_limiter.is_allowed("user:1", max_requests=100, window=60)
        assert result is True

    @pytest.mark.asyncio
    async def test_check_rate_limit_allowed(self, rate_limiter):
        """测试限流检查允许"""
        rate_limiter.is_allowed = AsyncMock(return_value=True)

        # 不应该抛出异常
        await rate_limiter.check_rate_limit(user_id=1, is_vip=False)

    @pytest.mark.asyncio
    async def test_check_rate_limit_exceeded(self, rate_limiter):
        """测试限流检查超限"""
        rate_limiter.is_allowed = AsyncMock(return_value=False)

        with pytest.raises(RateLimitError):
            await rate_limiter.check_rate_limit(user_id=1, is_vip=False)


class TestHotQuestionCache:
    """热门问题缓存测试"""

    @pytest.fixture
    def mock_redis(self):
        """模拟 Redis"""
        mock = MagicMock()
        mock.get = AsyncMock(return_value=None)
        mock.set = AsyncMock()
        mock.get_client = AsyncMock()
        return mock

    @pytest.fixture
    def hot_cache(self, mock_redis):
        """创建热门问题缓存"""
        return HotQuestionCache(mock_redis)

    @pytest.mark.asyncio
    async def test_get_answer_not_cached(self, hot_cache):
        """测试获取未缓存的问题答案"""
        result = await hot_cache.get_answer("测试问题")
        assert result is None

    @pytest.mark.asyncio
    async def test_set_answer(self, hot_cache):
        """测试缓存问题答案"""
        await hot_cache.set_answer("测试问题", "测试答案", ttl=3600)
        hot_cache.redis.set.assert_called_once()

    @pytest.mark.asyncio
    async def test_increment_score(self, hot_cache):
        """测试增加问题热度"""
        mock_client = MagicMock()
        mock_client.zincrby = AsyncMock()
        hot_cache.redis.get_client = AsyncMock(return_value=mock_client)

        await hot_cache.increment_score("测试问题")
        mock_client.zincrby.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_top_questions(self, hot_cache):
        """测试获取热门问题列表"""
        mock_client = MagicMock()
        mock_client.zrevrange = AsyncMock(return_value=["问题1", "问题2"])
        hot_cache.redis.get_client = AsyncMock(return_value=mock_client)

        result = await hot_cache.get_top_questions(limit=10)
        assert len(result) == 2
