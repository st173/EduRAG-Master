"""
依赖注入
"""
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.config import settings
from src.core.security import decode_token, TokenData
from src.core.exceptions import RateLimitError
from src.services.retrieval.hybrid import HybridRetriever
from src.services.knowledge_base import KnowledgeBaseService
from src.services.agents.router_agent import RouterAgent
from src.services.agents.tutor_agent import TutorAgent
from src.services.agents.vocab_agent import VocabAgent
from src.services.agents.planner_agent import PlannerAgent

security = HTTPBearer()


# Agent 单例
_kb_service: Optional[KnowledgeBaseService] = None
_router_agent: Optional[RouterAgent] = None
_tutor_agent: Optional[TutorAgent] = None
_vocab_agent: Optional[VocabAgent] = None
_planner_agent: Optional[PlannerAgent] = None


async def get_kb_service() -> KnowledgeBaseService:
    """获取知识库服务"""
    global _kb_service
    if _kb_service is None:
        _kb_service = KnowledgeBaseService()
        await _kb_service.retriever.initialize()
    return _kb_service


async def get_router_agent() -> RouterAgent:
    """获取路由 Agent"""
    global _router_agent
    if _router_agent is None:
        _router_agent = RouterAgent()
    return _router_agent


async def get_tutor_agent() -> TutorAgent:
    """获取 Tutor Agent"""
    global _tutor_agent
    if _tutor_agent is None:
        _tutor_agent = TutorAgent()
    return _tutor_agent


async def get_vocab_agent() -> VocabAgent:
    """获取 Vocab Agent"""
    global _vocab_agent
    if _vocab_agent is None:
        _vocab_agent = VocabAgent()
    return _vocab_agent


async def get_planner_agent() -> PlannerAgent:
    """获取 Planner Agent"""
    global _planner_agent
    if _planner_agent is None:
        _planner_agent = PlannerAgent()
    return _planner_agent


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> TokenData:
    """获取当前用户"""
    token = credentials.credentials
    return decode_token(token)


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    ),
) -> Optional[TokenData]:
    """获取当前用户（可选）"""
    if credentials is None:
        return None
    try:
        return decode_token(credentials.credentials)
    except Exception:
        # Token 无效时返回 None
        return None


def get_user_id(user: Optional[TokenData] = Depends(get_current_user_optional)) -> Optional[int]:
    """获取用户 ID"""
    return user.user_id if user else None


async def get_rate_limiter():
    """获取限流器"""
    from src.services.cache.redis_cache import get_cache, RateLimiter
    redis_cache = await get_cache()
    return RateLimiter(redis_cache)


async def check_rate_limit(
    user: Optional[TokenData] = Depends(get_current_user_optional),
) -> Optional[TokenData]:
    """检查限流（依赖项）"""
    try:
        rate_limiter = await get_rate_limiter()
        user_id = user.user_id if user else 0  # 0 表示匿名用户
        is_vip = user.is_vip if user else False
        await rate_limiter.check_rate_limit(user_id, is_vip)
        return user
    except RateLimitError as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"请求过于频繁，请 {e.retry_after} 秒后重试",
            headers={"Retry-After": str(e.retry_after)},
        )
