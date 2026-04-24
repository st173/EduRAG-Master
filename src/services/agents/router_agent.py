"""
路由 Agent
意图识别 + Agent 分发
"""
import asyncio
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict, Any

from openai import AsyncOpenAI

from src.core.config import settings
from src.models.chat import IntentType


@dataclass
class IntentResult:
    """意图识别结果"""
    intent: IntentType
    confidence: float
    entities: Dict[str, Any]
    sub_intents: List[str] = None


class RouterAgent:
    """路由 Agent - 意图识别与分发"""

    INTENT_DESCRIPTIONS = {
        IntentType.QUESTION_SEARCH: "真题检索 - 用户想查找特定题目、解析或答案",
        IntentType.VOCAB_QUERY: "词汇查询 - 用户想查询单词含义、用法或记忆方法",
        IntentType.KNOWLEDGE_EXPLAIN: "知识点讲解 - 用户想了解某个语法点、技巧或概念",
        IntentType.LEARNING_PLAN: "学习规划 - 用户想制定学习计划或查看进度",
        IntentType.MISTAKE_ANALYSIS: "错题分析 - 用户想分析错题原因或查看错题本",
        IntentType.GENERAL_CHAT: "通用对话 - 其他类型的对话",
    }

    def __init__(self):
        self.llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=30.0,
            max_retries=2,
        )
        self.model = settings.model_name

    async def _call_llm_with_retry(self, messages: List[Dict[str, str]], max_tokens: int = 200):
        """带重试的 LLM 调用"""
        last_error = None
        for attempt in range(3):
            try:
                return await self.llm.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.1,
                )
            except Exception as e:
                last_error = e
                error_msg = str(e)
                if "502" in error_msg or "server_error" in error_msg:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise
        raise last_error

    async def classify_intent(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> IntentResult:
        """
        分类意图

        Args:
            query: 用户查询
            context: 上下文信息

        Returns:
            IntentResult: 意图识别结果
        """
        prompt = self._build_classification_prompt(query, context)

        try:
            response = await self._call_llm_with_retry(
                messages=[{"role": "user", "content": prompt}]
            )
            return self._parse_response(response.choices[0].message.content)

        except Exception as e:
            # 默认返回通用对话
            return IntentResult(
                intent=IntentType.GENERAL_CHAT,
                confidence=0.5,
                entities={},
            )

    def _build_classification_prompt(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """构建分类提示"""
        intent_list = "\n".join(
            f"- {intent.value}: {desc}"
            for intent, desc in self.INTENT_DESCRIPTIONS.items()
        )

        context_info = ""
        if context:
            context_info = f"""
上下文信息:
- 最近话题: {context.get('recent_topic', '无')}
- 考试类型: {context.get('exam_type', '考研')}
- 用户等级: {context.get('user_level', '未知')}
"""

        return f"""你是一个意图分类器。请分析用户查询的意图，并返回 JSON 格式的结果。

可选意图:
{intent_list}
{context_info}
用户查询: {query}

请返回 JSON 格式:
{{
    "intent": "意图名称",
    "confidence": 0.95,
    "entities": {{
        "keyword": "提取的关键词",
        "year": "年份（如有）",
        "question_number": "题号（如有）"
    }}
}}

只返回 JSON，不要解释。"""

    def _parse_response(self, response: str) -> IntentResult:
        """解析响应"""
        import json
        import re

        # 提取 JSON
        json_match = re.search(r'\{[\s\S]*\}', response)
        if not json_match:
            return IntentResult(
                intent=IntentType.GENERAL_CHAT,
                confidence=0.5,
                entities={},
            )

        try:
            data = json.loads(json_match.group())

            # 映射意图
            intent_map = {
                "question_search": IntentType.QUESTION_SEARCH,
                "vocab_query": IntentType.VOCAB_QUERY,
                "knowledge_explain": IntentType.KNOWLEDGE_EXPLAIN,
                "learning_plan": IntentType.LEARNING_PLAN,
                "mistake_analysis": IntentType.MISTAKE_ANALYSIS,
                "general_chat": IntentType.GENERAL_CHAT,
            }

            intent_str = data.get("intent", "general_chat")
            intent = intent_map.get(intent_str, IntentType.GENERAL_CHAT)

            return IntentResult(
                intent=intent,
                confidence=float(data.get("confidence", 0.5)),
                entities=data.get("entities", {}),
            )

        except Exception:
            return IntentResult(
                intent=IntentType.GENERAL_CHAT,
                confidence=0.5,
                entities={},
            )

    async def route(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        路由分发

        Returns:
            dict: {
                "intent": IntentType,
                "confidence": float,
                "entities": dict,
                "agent": "tutor" | "vocab" | "planner" | "general"
            }
        """
        intent_result = await self.classify_intent(query, context)

        # 映射到 Agent
        agent_map = {
            IntentType.QUESTION_SEARCH: "tutor",
            IntentType.KNOWLEDGE_EXPLAIN: "tutor",
            IntentType.VOCAB_QUERY: "vocab",
            IntentType.LEARNING_PLAN: "planner",
            IntentType.MISTAKE_ANALYSIS: "tutor",
            IntentType.GENERAL_CHAT: "general",
        }

        return {
            "intent": intent_result.intent,
            "confidence": intent_result.confidence,
            "entities": intent_result.entities,
            "agent": agent_map.get(intent_result.intent, "general"),
        }


class IntentClassifier:
    """意图分类器（规则 + LLM 混合）"""

    # 关键词规则
    KEYWORDS = {
        IntentType.VOCAB_QUERY: [
            "单词", "词汇", "什么意思", "怎么读", "例句",
            "记忆", "word", "vocabulary", "meaning",
            "翻译", "译为", "英文怎么说", "中文意思",
        ],
        IntentType.QUESTION_SEARCH: [
            "真题", "题目", "第几题", "答案", "解析",
            "阅读", "听力", "写作", "翻译", "完形",
            "选什么", "为什么选", "怎么做",
        ],
        IntentType.KNOWLEDGE_EXPLAIN: [
            "语法", "句型", "时态", "从句", "虚拟语气",
            "技巧", "方法", "怎么学", "如何提高",
            "讲解", "解释", "什么是", "怎样理解",
        ],
        IntentType.LEARNING_PLAN: [
            "计划", "规划", "进度", "安排", "时间",
            "复习", "备考", "冲刺", "训练", "学习计划",
            "备考计划", "复习计划", "训练计划", "学习安排",
            "怎么准备", "如何备考", "备考建议", "学习路线",
            "提分", "目标", "考到", "达到", "分以上",
        ],
        IntentType.MISTAKE_ANALYSIS: [
            "错题", "错误", "做错", "不会", "不懂",
            "为什么错", "分析", "薄弱", "弱项",
        ],
    }

    def classify_by_keywords(self, query: str) -> Optional[IntentType]:
        """基于关键词的快速分类"""
        query_lower = query.lower()

        for intent, keywords in self.KEYWORDS.items():
            for keyword in keywords:
                if keyword in query_lower:
                    return intent

        return None
