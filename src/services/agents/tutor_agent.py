"""
Tutor Agent
真题解析、知识点讲解、举一反三
"""
import asyncio
from dataclasses import dataclass
from typing import List, Optional, Dict, Any, AsyncGenerator

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from src.core.config import settings
from src.services.knowledge_base import KnowledgeBaseService
from src.utils.prompt_templates import TUTOR_PROMPT


@dataclass
class TutorResponse:
    """Tutor 响应"""
    answer: str
    sources: List[Dict[str, Any]]
    related_questions: List[str]
    knowledge_points: List[str]


class TutorAgent:
    """Tutor Agent - 真题解析与知识点讲解"""

    def __init__(self):
        self.llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=60.0,
            max_retries=2,
        )
        self.model = settings.model_name
        self.kb_service: Optional[KnowledgeBaseService] = None

    async def _get_kb_service(self) -> KnowledgeBaseService:
        """获取知识库服务"""
        if self.kb_service is None:
            self.kb_service = KnowledgeBaseService()
            await self.kb_service.retriever.initialize()
        return self.kb_service

    async def _call_llm_with_retry(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = None,
        temperature: float = None,
        stream: bool = False,
    ):
        """带重试的 LLM 调用"""
        max_tokens = max_tokens or settings.max_tokens
        temperature = temperature or settings.temperature

        last_error = None
        for attempt in range(3):
            try:
                return await self.llm.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    stream=stream,
                )
            except Exception as e:
                last_error = e
                error_msg = str(e)
                # 如果是 502 或服务器错误，等待后重试
                if "502" in error_msg or "server_error" in error_msg:
                    await asyncio.sleep(2 ** attempt)
                    continue
                # 其他错误直接抛出
                raise

        raise last_error

    async def answer(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        use_rag: bool = True,
    ) -> TutorResponse:
        """
        回答问题

        Args:
            query: 用户问题
            context: 上下文信息
            use_rag: 是否使用 RAG

        Returns:
            TutorResponse: 回答结果
        """
        # 检索相关内容
        sources = []
        if use_rag:
            try:
                kb = await self._get_kb_service()
                search_results = await kb.search(query, top_k=settings.rerank_top_k)
                sources = [
                    {
                        "id": r["id"],
                        "content": r["content"],
                        "score": r["score"],
                        "metadata": r.get("metadata", {}),
                    }
                    for r in search_results
                ]
            except Exception as e:
                print(f"检索失败: {e}")
                sources = []

        # 构建提示
        prompt = self._build_prompt(query, sources, context)

        # 生成回答（带重试）
        response = await self._call_llm_with_retry(
            messages=[
                {"role": "system", "content": TUTOR_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )

        answer = response.choices[0].message.content

        # 解析回答
        return self._parse_answer(answer, sources)

    async def stream_answer(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        use_rag: bool = True,
    ) -> AsyncGenerator[str, None]:
        """
        流式回答

        Yields:
            str: 回答片段
        """
        # 检索相关内容
        sources = []
        if use_rag:
            try:
                kb = await self._get_kb_service()
                search_results = await kb.search(query, top_k=settings.rerank_top_k)
                sources = [
                    {
                        "id": r["id"],
                        "content": r["content"],
                        "score": r["score"],
                        "metadata": r.get("metadata", {}),
                    }
                    for r in search_results
                ]
            except Exception as e:
                print(f"检索失败: {e}")

        # 构建提示
        prompt = self._build_prompt(query, sources, context)

        # 流式生成（带重试）
        stream = await self._call_llm_with_retry(
            messages=[
                {"role": "system", "content": TUTOR_PROMPT},
                {"role": "user", "content": prompt},
            ],
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

        # 输出来源引用
        if sources:
            yield "\n\n---\n**参考来源:**\n"
            seen_ids = set()
            for source in sources[:3]:
                doc_id = source.get("id", "")
                title = source.get("metadata", {}).get("title", "未知来源")
                if doc_id not in seen_ids:
                    yield f"\n- [doc_id: {doc_id}] {title}"
                    seen_ids.add(doc_id)

    def _build_prompt(
        self,
        query: str,
        sources: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """构建提示"""
        # 构建上下文
        context_text = ""
        if sources:
            context_text = "【知识库参考资料】\n\n"
            for i, source in enumerate(sources, 1):
                title = source.get("metadata", {}).get("title", "资料")
                doc_id = source.get("id", f"doc_{i}")
                exam_type = source.get("metadata", {}).get("exam_type", "")
                question_type = source.get("metadata", {}).get("question_type", "")

                context_text += f"[doc_id: {doc_id}] 【{title}】\n"
                if exam_type:
                    context_text += f"考试类型: {exam_type}\n"
                if question_type:
                    context_text += f"题型: {question_type}\n"
                context_text += f"内容:\n{source['content'][:800]}\n\n"
        else:
            context_text = "【知识库状态】知识库中没有找到相关参考资料。\n\n"

        # 上下文信息
        context_info = ""
        if context:
            if context.get("exam_type"):
                context_info += f"考试类型: {context['exam_type']}\n"
            if context.get("year"):
                context_info += f"年份: {context['year']}\n"

        prompt = f"""{context_text}
用户问题: {query}

{context_info}

请严格基于以上知识库资料回答问题。

【重要约束】
1. 如果知识库中没有相关内容，必须回答："抱歉，知识库中暂无相关内容，无法准确回答该问题。"
2. 引用资料时使用格式: [doc_id: xxx]
3. 禁止编造知识库中不存在的内容
4. 回答要结构化，使用标题和列表

请开始回答:"""
        return prompt

    def _parse_answer(
        self,
        answer: str,
        sources: List[Dict[str, Any]],
    ) -> TutorResponse:
        """解析回答"""
        # 提取知识点
        knowledge_points = self._extract_knowledge_points(answer)

        # 生成相关问题
        related_questions = self._generate_related_questions(answer)

        return TutorResponse(
            answer=answer,
            sources=sources,
            related_questions=related_questions,
            knowledge_points=knowledge_points,
        )

    def _extract_knowledge_points(self, text: str) -> List[str]:
        """提取知识点"""
        import re

        # 简单的关键词提取
        patterns = [
            r"知识点[：:]\s*([^\n]+)",
            r"考点[：:]\s*([^\n]+)",
            r"重点[：:]\s*([^\n]+)",
        ]

        points = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            points.extend(matches)

        return points[:5]

    def _generate_related_questions(self, text: str) -> List[str]:
        """生成相关问题"""
        # 简单实现：返回预设问题
        return [
            "这道题还有其他解法吗？",
            "相关的知识点有哪些？",
            "类似的题目怎么解答？",
        ]

    async def explain_knowledge(
        self,
        topic: str,
        level: str = "medium",
    ) -> str:
        """
        讲解知识点

        Args:
            topic: 知识点主题
            level: 讲解深度 (easy/medium/hard)
        """
        # 检索相关内容
        try:
            kb = await self._get_kb_service()
            results = await kb.search(topic, top_k=5)
            context = "\n\n".join(r["content"] for r in results[:3])
        except Exception:
            context = ""

        prompt = f"""请讲解以下知识点，难度级别: {level}

知识点: {topic}

参考资料:
{context[:1000] if context else '无'}

请提供:
1. 概念解释
2. 使用场景
3. 常见错误
4. 练习建议
"""

        response = await self.llm.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=settings.max_tokens,
            temperature=0.7,
        )

        return response.choices[0].message.content
