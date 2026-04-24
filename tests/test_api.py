"""
API 接口测试
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from fastapi import FastAPI

from src.api.v1.chat import router, ChatRequest, ChatResponse
from src.models.chat import IntentType


class TestChatAPI:
    """聊天 API 测试"""

    @pytest.fixture
    def app(self):
        """创建测试应用"""
        app = FastAPI()
        app.include_router(router)
        return app

    @pytest.fixture
    def client(self, app):
        """创建测试客户端"""
        return TestClient(app)

    def test_chat_request_model(self):
        """测试聊天请求模型"""
        request = ChatRequest(
            query="测试问题",
            session_id="test_session",
            stream=True,
        )

        assert request.query == "测试问题"
        assert request.session_id == "test_session"
        assert request.stream is True

    def test_chat_response_model(self):
        """测试聊天响应模型"""
        response = ChatResponse(
            answer="测试回答",
            intent="general_chat",
            sources=[{"id": "1", "content": "来源1"}],
            related_questions=["相关问题1"],
        )

        assert response.answer == "测试回答"
        assert response.intent == "general_chat"
        assert len(response.sources) == 1
        assert len(response.related_questions) == 1


class TestIntentClassification:
    """意图分类测试"""

    def test_intent_types(self):
        """测试意图类型"""
        assert IntentType.VOCAB_QUERY.value == "vocab_query"
        assert IntentType.QUESTION_SEARCH.value == "question_search"
        assert IntentType.KNOWLEDGE_EXPLAIN.value == "knowledge_explain"
        assert IntentType.LEARNING_PLAN.value == "learning_plan"
        assert IntentType.MISTAKE_ANALYSIS.value == "mistake_analysis"
        assert IntentType.GENERAL_CHAT.value == "general_chat"


class TestPromptTemplates:
    """Prompt 模板测试"""

    def test_tutor_prompt_exists(self):
        """测试 Tutor Prompt 存在"""
        from src.utils.prompt_templates import TUTOR_PROMPT

        assert TUTOR_PROMPT is not None
        assert "引用溯源" in TUTOR_PROMPT
        assert "doc_id" in TUTOR_PROMPT
        assert "防幻觉" in TUTOR_PROMPT

    def test_vocab_prompt_exists(self):
        """测试词汇 Prompt 存在"""
        from src.utils.prompt_templates import VOCAB_PROMPT

        assert VOCAB_PROMPT is not None
        assert "音标" in VOCAB_PROMPT
        assert "例句" in VOCAB_PROMPT

    def test_planner_prompt_exists(self):
        """测试规划 Prompt 存在"""
        from src.utils.prompt_templates import PLANNER_PROMPT

        assert PLANNER_PROMPT is not None
        assert "目标导向" in PLANNER_PROMPT


class TestConfig:
    """配置测试"""

    def test_settings_defaults(self):
        """测试默认配置"""
        from src.core.config import settings

        assert settings.bm25_weight == 0.3
        assert settings.vector_weight == 0.7
        assert settings.retrieval_top_k == 10
        assert settings.rerank_top_k == 5

    def test_llm_config(self):
        """测试 LLM 配置"""
        from src.core.config import settings

        config = settings.llm_config
        assert "api_key" in config
        assert "base_url" in config
        assert "model" in config


class TestExceptions:
    """异常测试"""

    def test_rate_limit_error(self):
        """测试限流异常"""
        from src.core.exceptions import RateLimitError

        error = RateLimitError(retry_after=60)
        assert error.retry_after == 60
        assert "429" in str(error.status_code)

    def test_edurag_exception(self):
        """测试基础异常"""
        from src.core.exceptions import EduRAGException

        error = EduRAGException(
            code="TEST_ERROR",
            message="测试错误",
        )
        assert error.code == "TEST_ERROR"
        assert error.message == "测试错误"
