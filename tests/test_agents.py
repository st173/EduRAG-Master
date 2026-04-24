"""
Agent 模块测试
"""
import pytest

from src.services.agents.router_agent import RouterAgent, IntentClassifier, IntentResult
from src.models.chat import IntentType


class TestIntentClassifier:
    """意图分类器测试"""

    def test_classify_by_keywords_vocab(self):
        """测试词汇查询关键词匹配"""
        classifier = IntentClassifier()

        result = classifier.classify_by_keywords("这个单词什么意思")
        assert result == IntentType.VOCAB_QUERY

        result = classifier.classify_by_keywords("如何记忆这个词汇")
        assert result == IntentType.VOCAB_QUERY

    def test_classify_by_keywords_question(self):
        """测试真题检索关键词匹配"""
        classifier = IntentClassifier()

        result = classifier.classify_by_keywords("这道真题怎么解")
        assert result == IntentType.QUESTION_SEARCH

        result = classifier.classify_by_keywords("阅读理解第3题选什么")
        assert result == IntentType.QUESTION_SEARCH

    def test_classify_by_keywords_knowledge(self):
        """测试知识点讲解关键词匹配"""
        classifier = IntentClassifier()

        result = classifier.classify_by_keywords("虚拟语气语法怎么用")
        assert result == IntentType.KNOWLEDGE_EXPLAIN

    def test_classify_by_keywords_no_match(self):
        """测试无匹配情况"""
        classifier = IntentClassifier()

        result = classifier.classify_by_keywords("今天天气怎么样")
        assert result is None


class TestRouterAgent:
    """路由 Agent 测试"""

    @pytest.mark.asyncio
    async def test_parse_response(self):
        """测试响应解析"""
        agent = RouterAgent()

        response = '{"intent": "vocab_query", "confidence": 0.95, "entities": {"keyword": "test"}}'
        result = agent._parse_response(response)

        assert result.intent == IntentType.VOCAB_QUERY
        assert result.confidence == 0.95
        assert result.entities.get("keyword") == "test"

    @pytest.mark.asyncio
    async def test_parse_response_invalid(self):
        """测试无效响应解析"""
        agent = RouterAgent()

        result = agent._parse_response("invalid json")

        assert result.intent == IntentType.GENERAL_CHAT
        assert result.confidence == 0.5


class TestTutorAgent:
    """Tutor Agent 测试"""

    def test_format_sources(self):
        """测试来源格式化"""
        from src.services.retrieval.hybrid import HybridResult

        agent = RouterAgent()  # 使用简单的 agent 测试

        # 这个测试需要实际的 TutorAgent 实例
        pytest.skip("需要完整的 TutorAgent 实例")


class TestVocabAgent:
    """词汇 Agent 测试"""

    @pytest.mark.asyncio
    async def test_parse_vocab_response(self):
        """测试词汇响应解析"""
        from src.services.agents.vocab_agent import VocabAgent

        agent = VocabAgent()

        response = '''{
            "word": "test",
            "phonetic": "/test/",
            "meaning": "n. 测试",
            "examples": ["This is a test."],
            "synonyms": ["exam"],
            "antonyms": []
        }'''

        result = agent._parse_vocab_response("test", response)

        assert result.word == "test"
        assert result.phonetic == "/test/"
        assert "测试" in result.meaning
        assert len(result.examples) == 1


class TestPlannerAgent:
    """规划 Agent 测试"""

    def test_calculate_priority(self):
        """测试优先级计算"""
        from src.services.agents.planner_agent import PlannerAgent

        agent = PlannerAgent()

        # 测试优先级计算
        priority = agent._calculate_priority({"review_count": 0})
        assert isinstance(priority, int)

    def test_analyze_weak_points(self):
        """测试弱项分析"""
        from src.services.agents.planner_agent import PlannerAgent

        agent = PlannerAgent()

        mistakes = [
            {"knowledge_point": "虚拟语气"},
            {"knowledge_point": "虚拟语气"},
            {"knowledge_point": "倒装句"},
        ]

        weak_points = agent._analyze_weak_points(mistakes, [])

        assert "虚拟语气" in weak_points
        assert weak_points[0] == "虚拟语气"  # 出现次数最多
