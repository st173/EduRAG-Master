"""
会话管理服务
多轮对话记忆、上下文管理
"""
import json
import time
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict

from src.core.config import settings
from src.services.cache.redis_cache import RedisCache


@dataclass
class Message:
    """对话消息"""
    role: str  # user, assistant, system
    content: str
    timestamp: float = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.metadata is None:
            self.metadata = {}


@dataclass
class SessionContext:
    """会话上下文"""
    session_id: str
    user_id: Optional[int] = None
    exam_type: str = "kaoyan"  # 当前讨论的考试类型
    recent_topic: Optional[str] = None  # 最近讨论的主题
    current_question_id: Optional[str] = None  # 当前讨论的题目ID
    messages: List[Message] = None
    created_at: float = None
    updated_at: float = None

    def __post_init__(self):
        if self.messages is None:
            self.messages = []
        if self.created_at is None:
            self.created_at = time.time()
        if self.updated_at is None:
            self.updated_at = time.time()


class SessionManager:
    """会话管理器"""

    def __init__(self, redis_cache: RedisCache):
        self.redis = redis_cache
        self.session_ttl = 3600 * 2  # 2小时过期
        self.max_messages = 20  # 最大消息数

    def _session_key(self, session_id: str) -> str:
        """生成会话键"""
        return f"session:{session_id}"

    async def create_session(
        self,
        session_id: str,
        user_id: Optional[int] = None,
        exam_type: str = "kaoyan",
    ) -> SessionContext:
        """创建新会话"""
        session = SessionContext(
            session_id=session_id,
            user_id=user_id,
            exam_type=exam_type,
        )
        await self.save_session(session)
        return session

    async def get_session(self, session_id: str) -> Optional[SessionContext]:
        """获取会话"""
        key = self._session_key(session_id)
        data = await self.redis.get_json(key)

        if data is None:
            return None

        # 反序列化消息
        messages = [Message(**m) for m in data.get("messages", [])]

        return SessionContext(
            session_id=data["session_id"],
            user_id=data.get("user_id"),
            exam_type=data.get("exam_type", "kaoyan"),
            recent_topic=data.get("recent_topic"),
            current_question_id=data.get("current_question_id"),
            messages=messages,
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )

    async def save_session(self, session: SessionContext):
        """保存会话"""
        session.updated_at = time.time()

        # 限制消息数量
        if len(session.messages) > self.max_messages:
            # 保留最近的消息
            session.messages = session.messages[-self.max_messages:]

        key = self._session_key(session.session_id)
        data = {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "exam_type": session.exam_type,
            "recent_topic": session.recent_topic,
            "current_question_id": session.current_question_id,
            "messages": [asdict(m) for m in session.messages],
            "created_at": session.created_at,
            "updated_at": session.updated_at,
        }

        await self.redis.set_json(key, data, self.session_ttl)

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> SessionContext:
        """添加消息到会话"""
        session = await self.get_session(session_id)

        if session is None:
            session = await self.create_session(session_id)

        message = Message(
            role=role,
            content=content,
            metadata=metadata,
        )
        session.messages.append(message)

        await self.save_session(session)
        return session

    async def update_context(
        self,
        session_id: str,
        exam_type: Optional[str] = None,
        recent_topic: Optional[str] = None,
        current_question_id: Optional[str] = None,
    ) -> SessionContext:
        """更新会话上下文"""
        session = await self.get_session(session_id)

        if session is None:
            session = await self.create_session(session_id)

        if exam_type:
            session.exam_type = exam_type
        if recent_topic:
            session.recent_topic = recent_topic
        if current_question_id:
            session.current_question_id = current_question_id

        await self.save_session(session)
        return session

    async def get_context_for_query(self, session_id: str) -> Dict[str, Any]:
        """获取用于查询改写的上下文"""
        session = await self.get_session(session_id)

        if session is None:
            return {
                "exam_type": "kaoyan",
                "recent_topic": None,
                "year": None,
            }

        return {
            "exam_type": session.exam_type,
            "recent_topic": session.recent_topic,
            "year": None,  # 可从 metadata 获取
            "recent_messages": [
                {"role": m.role, "content": m.content[:100]}
                for m in session.messages[-3:]
            ],
        }

    async def get_chat_history(
        self,
        session_id: str,
        limit: int = 10,
    ) -> List[Dict[str, str]]:
        """获取对话历史（用于LLM上下文）"""
        session = await self.get_session(session_id)

        if session is None:
            return []

        messages = session.messages[-limit:]
        return [
            {"role": m.role, "content": m.content}
            for m in messages
        ]

    async def clear_session(self, session_id: str):
        """清空会话"""
        key = self._session_key(session_id)
        await self.redis.delete(key)

    async def delete_session(self, session_id: str):
        """删除会话"""
        await self.clear_session(session_id)


# 全局会话管理器
_session_manager: Optional[SessionManager] = None


async def get_session_manager() -> SessionManager:
    """获取会话管理器实例"""
    global _session_manager
    if _session_manager is None:
        from src.services.cache.redis_cache import get_cache
        redis_cache = await get_cache()
        _session_manager = SessionManager(redis_cache)
    return _session_manager