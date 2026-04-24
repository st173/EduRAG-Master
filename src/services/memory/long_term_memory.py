"""
长期记忆服务
整合短期会话记忆和长期向量记忆
"""
import time
from typing import Optional, List, Dict, Any
from dataclasses import dataclass

from src.core.config import settings
from src.services.memory.conversation_memory import ConversationMemoryStore, get_memory_store
from src.services.session_manager import SessionManager


@dataclass
class MemoryContext:
    """记忆上下文"""
    # 短期记忆（当前会话）
    recent_messages: List[Dict[str, str]]
    session_context: Dict[str, Any]

    # 长期记忆（语义检索）
    relevant_memories: List[Dict[str, Any]]

    # 上下文摘要
    summary: str


class LongTermMemoryService:
    """长期记忆服务"""

    def __init__(self):
        self.memory_store = get_memory_store()
        self._summarizer = None  # LLM摘要器

    async def _get_summarizer(self):
        """获取摘要器"""
        if self._summarizer is None:
            from openai import AsyncOpenAI
            self._summarizer = AsyncOpenAI(
                api_key=settings.api_key,
                base_url=settings.base_url,
                timeout=30.0,
            )
        return self._summarizer

    async def add_conversation(
        self,
        user_id: Optional[int],
        session_id: str,
        role: str,
        content: str,
        exam_type: Optional[str] = None,
        topics: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[str]:
        """
        添加对话到长期记忆

        同时存储到：
        1. 短期会话记忆（SessionManager）
        2. 长期向量记忆（ConversationMemoryStore）
        """
        # 存储到长期向量记忆
        memory_id = await self.memory_store.add_memory(
            user_id=user_id,
            session_id=session_id,
            role=role,
            content=content,
            exam_type=exam_type,
            metadata=metadata,
        )

        return memory_id

    async def retrieve_relevant_memories(
        self,
        query: str,
        user_id: Optional[int] = None,
        exam_type: Optional[str] = None,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        检索相关长期记忆

        基于语义相似度检索历史对话
        """
        memories = await self.memory_store.search_memories(
            query=query,
            user_id=user_id,
            exam_type=exam_type,
            top_k=top_k,
        )

        return memories

    async def get_memory_context(
        self,
        query: str,
        session_manager: SessionManager,
        session_id: str,
        user_id: Optional[int] = None,
        include_long_term: bool = True,
        long_term_top_k: int = 3,
    ) -> MemoryContext:
        """
        获取完整的记忆上下文

        整合短期会话记忆和长期语义记忆
        """
        # 1. 获取短期会话记忆
        recent_messages = await session_manager.get_chat_history(session_id, limit=6)
        session_context = await session_manager.get_context_for_query(session_id)

        # 2. 获取长期语义记忆
        relevant_memories = []
        if include_long_term:
            relevant_memories = await self.retrieve_relevant_memories(
                query=query,
                user_id=user_id,
                exam_type=session_context.get("exam_type"),
                top_k=long_term_top_k,
            )

        # 3. 生成上下文摘要
        summary = await self._generate_context_summary(
            recent_messages=recent_messages,
            relevant_memories=relevant_memories,
            session_context=session_context,
        )

        return MemoryContext(
            recent_messages=recent_messages,
            session_context=session_context,
            relevant_memories=relevant_memories,
            summary=summary,
        )

    async def _generate_context_summary(
        self,
        recent_messages: List[Dict[str, str]],
        relevant_memories: List[Dict[str, Any]],
        session_context: Dict[str, Any],
    ) -> str:
        """生成上下文摘要"""
        parts = []

        # 会话上下文
        if session_context.get("recent_topic"):
            parts.append(f"最近讨论: {session_context['recent_topic']}")
        if session_context.get("exam_type"):
            parts.append(f"考试类型: {session_context['exam_type']}")

        # 相关历史记忆
        if relevant_memories:
            topics = set()
            for mem in relevant_memories[:3]:
                metadata = mem.get("metadata", {})
                mem_topics = metadata.get("topics", "")
                if mem_topics:
                    topics.update(mem_topics.split(","))
            if topics:
                parts.append(f"相关话题: {', '.join(list(topics)[:3])}")

        return " | ".join(parts) if parts else "新对话"

    async def build_llm_context(
        self,
        query: str,
        memory_context: MemoryContext,
        max_context_length: int = 2000,
    ) -> str:
        """
        构建 LLM 上下文提示

        将短期记忆和长期记忆整合为上下文提示
        """
        context_parts = []

        # 1. 会话上下文
        if memory_context.summary:
            context_parts.append(f"【上下文】{memory_context.summary}")

        # 2. 短期记忆（最近对话）
        if memory_context.recent_messages:
            context_parts.append("\n【近期对话】")
            for msg in memory_context.recent_messages[-4:]:  # 最近4条
                role_name = "用户" if msg["role"] == "user" else "助手"
                content = msg["content"][:150]  # 限制长度
                context_parts.append(f"{role_name}: {content}")

        # 3. 长期记忆（相关历史）
        if memory_context.relevant_memories:
            context_parts.append("\n【历史相关对话】")
            for mem in memory_context.relevant_memories[:2]:  # 最多2条
                content = mem["content"][:200]
                relevance = mem.get("relevance", 0)
                context_parts.append(f"[相关度:{relevance:.2f}] {content}")

        context_str = "\n".join(context_parts)

        # 检查长度
        if len(context_str) > max_context_length:
            context_str = context_str[:max_context_length] + "..."

        return context_str

    async def summarize_conversation(
        self,
        messages: List[Dict[str, str]],
    ) -> str:
        """
        总结对话内容

        用于压缩长期记忆，减少存储和检索开销
        """
        if not messages:
            return ""

        try:
            llm = await self._get_summarizer()

            # 构建摘要提示
            conversation_text = "\n".join([
                f"{'用户' if m['role'] == 'user' else '助手'}: {m['content'][:200]}"
                for m in messages
            ])

            prompt = f"""请用1-2句话总结以下对话的主要内容：

{conversation_text}

摘要:"""

            response = await llm.chat.completions.create(
                model=settings.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.3,
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"摘要生成失败: {e}")
            return ""

    def get_memory_stats(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        """获取记忆统计信息"""
        return {
            "total_memories": self.memory_store.get_memory_count(user_id),
            "storage_type": "chromadb_vector",
        }


# 全局实例
_memory_service: Optional[LongTermMemoryService] = None


def get_memory_service() -> LongTermMemoryService:
    """获取长期记忆服务实例"""
    global _memory_service
    if _memory_service is None:
        _memory_service = LongTermMemoryService()
    return _memory_service
