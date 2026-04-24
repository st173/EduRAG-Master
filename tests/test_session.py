"""
会话管理测试
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from src.services.session_manager import (
    SessionManager,
    SessionContext,
    Message,
)


class TestMessage:
    """消息测试"""

    def test_create_message(self):
        """测试创建消息"""
        msg = Message(
            role="user",
            content="测试消息",
        )

        assert msg.role == "user"
        assert msg.content == "测试消息"
        assert msg.timestamp is not None
        assert msg.metadata == {}

    def test_message_with_metadata(self):
        """测试带元数据的消息"""
        msg = Message(
            role="assistant",
            content="回复消息",
            metadata={"intent": "vocab_query"}
        )

        assert msg.metadata["intent"] == "vocab_query"


class TestSessionContext:
    """会话上下文测试"""

    def test_create_session_context(self):
        """测试创建会话上下文"""
        ctx = SessionContext(
            session_id="test_session",
        )

        assert ctx.session_id == "test_session"
        assert ctx.exam_type == "kaoyan"
        assert ctx.messages == []
        assert ctx.created_at is not None

    def test_session_context_with_messages(self):
        """测试带消息的会话上下文"""
        messages = [
            Message(role="user", content="问题1"),
            Message(role="assistant", content="回答1"),
        ]

        ctx = SessionContext(
            session_id="test_session",
            messages=messages,
        )

        assert len(ctx.messages) == 2


class TestSessionManager:
    """会话管理器测试"""

    @pytest.fixture
    def mock_redis(self):
        """模拟 Redis"""
        mock = MagicMock()
        mock.get_json = AsyncMock(return_value=None)
        mock.set_json = AsyncMock()
        mock.delete = AsyncMock()
        return mock

    @pytest.fixture
    def session_manager(self, mock_redis):
        """创建会话管理器"""
        manager = SessionManager(mock_redis)
        return manager

    def test_session_key(self, session_manager):
        """测试会话键生成"""
        key = session_manager._session_key("test123")
        assert key == "session:test123"

    @pytest.mark.asyncio
    async def test_create_session(self, session_manager):
        """测试创建会话"""
        session = await session_manager.create_session(
            "test_session",
            user_id=1,
            exam_type="ielts",
        )

        assert session.session_id == "test_session"
        assert session.user_id == 1
        assert session.exam_type == "ielts"

    @pytest.mark.asyncio
    async def test_get_session_not_found(self, session_manager):
        """测试获取不存在的会话"""
        session = await session_manager.get_session("nonexistent")
        assert session is None

    @pytest.mark.asyncio
    async def test_get_context_for_query(self, session_manager):
        """测试获取查询上下文"""
        context = await session_manager.get_context_for_query("test_session")

        assert "exam_type" in context
        assert "recent_topic" in context
