"""
聊天接口
流式问答 + SSE + 多轮对话记忆 + 长期向量记忆
"""
import asyncio
import json
from typing import Optional, List, AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.api.deps import (
    get_router_agent,
    get_tutor_agent,
    get_vocab_agent,
    get_planner_agent,
    get_current_user_optional,
)
from src.models.chat import IntentType
from src.services.agents.router_agent import RouterAgent
from src.services.agents.tutor_agent import TutorAgent
from src.services.agents.vocab_agent import VocabAgent
from src.services.agents.planner_agent import PlannerAgent
from src.core.security import TokenData
from src.core.config import settings

router = APIRouter(prefix="/chat", tags=["chat"])


# 简单测试端点
@router.get("/test-stream")
async def test_stream():
    """测试流式输出"""
    async def generator():
        for i in range(5):
            yield f"data: {json.dumps({'type': 'content', 'data': f'message {i}'})}\n\n"
            await asyncio.sleep(0.1)
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(
        generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


# 请求模型
class ChatRequest(BaseModel):
    """聊天请求"""
    query: str
    session_id: Optional[str] = None
    context: Optional[dict] = None
    stream: bool = True


class ChatResponse(BaseModel):
    """聊天响应"""
    answer: str
    intent: str
    sources: List[dict]
    related_questions: List[str] = []


# 响应模型
class IntentResponse(BaseModel):
    """意图响应"""
    intent: str
    confidence: float
    entities: dict
    agent: str


async def get_session_manager():
    """获取会话管理器"""
    from src.services.session_manager import get_session_manager as _get_sm
    return await _get_sm()


async def get_hot_question_cache():
    """获取热门问题缓存"""
    from src.services.cache.redis_cache import get_cache, HotQuestionCache
    redis_cache = await get_cache()
    return HotQuestionCache(redis_cache)


async def get_memory_service():
    """获取长期记忆服务"""
    from src.services.memory.long_term_memory import get_memory_service as _get_ms
    return _get_ms()


@router.post("/intent", response_model=IntentResponse)
async def classify_intent(
    query: str,
    router_agent: RouterAgent = Depends(get_router_agent),
):
    """识别意图"""
    result = await router_agent.route(query)
    return IntentResponse(
        intent=result["intent"].value,
        confidence=result["confidence"],
        entities=result["entities"],
        agent=result["agent"],
    )


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatRequest,
    user: Optional[TokenData] = Depends(get_current_user_optional),
    router_agent: RouterAgent = Depends(get_router_agent),
    tutor_agent: TutorAgent = Depends(get_tutor_agent),
    vocab_agent: VocabAgent = Depends(get_vocab_agent),
    planner_agent: PlannerAgent = Depends(get_planner_agent),
):
    """
    聊天问答（非流式）
    支持多轮对话记忆和长期向量记忆
    """
    # 获取记忆服务
    session_manager = await get_session_manager()
    memory_service = await get_memory_service()

    # 获取或创建会话
    session_id = request.session_id or "default"
    user_id = user.user_id if user else None

    # 获取记忆上下文（短期+长期）
    memory_context = await memory_service.get_memory_context(
        query=request.query,
        session_manager=session_manager,
        session_id=session_id,
        user_id=user_id,
        include_long_term=True,
    )

    # 合并上下文
    merged_context = request.context or {}
    merged_context.update(memory_context.session_context)
    merged_context["memory_context"] = memory_context.summary
    merged_context["relevant_memories"] = [
        {"content": m["content"][:200], "relevance": m["relevance"]}
        for m in memory_context.relevant_memories[:2]
    ]

    # 意图识别
    route_result = await router_agent.route(request.query, merged_context)
    agent_type = route_result["agent"]
    intent = route_result["intent"]

    # 记录用户消息到短期和长期记忆
    await session_manager.add_message(
        session_id,
        role="user",
        content=request.query,
        metadata={"intent": intent.value}
    )
    await memory_service.add_conversation(
        user_id=user_id,
        session_id=session_id,
        role="user",
        content=request.query,
        exam_type=merged_context.get("exam_type"),
    )

    # 分发到对应 Agent
    if agent_type == "vocab":
        # 词汇查询
        word = route_result["entities"].get("keyword", request.query)
        vocab_entry = await vocab_agent.lookup(word)
        answer = f"**{vocab_entry.word}** {vocab_entry.phonetic or ''}\n\n{vocab_entry.meaning}"
        if vocab_entry.examples:
            answer += "\n\n**例句:**\n" + "\n".join(f"- {ex}" for ex in vocab_entry.examples[:3])
        sources = []
        related_questions = [f"如何记忆单词 {word}?", f"{word} 的同义词有哪些?"]

    elif agent_type == "planner":
        # 学习规划
        entities = route_result["entities"]
        exam_type = "雅思"
        target_score = "7.0"

        query_lower = request.query.lower()
        if "考研" in query_lower:
            exam_type = "考研"
            target_score = "70"
        elif "托福" in query_lower:
            exam_type = "托福"
            target_score = "100"
        elif "雅思" in query_lower:
            exam_type = "雅思"
            target_score = "7.0"

        import re
        score_match = re.search(r'(\d+\.?\d*)\s*分', request.query)
        if score_match:
            target_score = score_match.group(1)

        answer = await planner_agent.generate_study_plan(
            request.query,
            exam_type=exam_type,
            target_score=target_score
        )
        sources = []
        related_questions = [
            f"{exam_type}听力如何提高？",
            f"{exam_type}阅读技巧有哪些？",
            f"{exam_type}写作如何备考？",
            f"{exam_type}口语怎么练习？"
        ]

    else:
        # Tutor Agent（默认）
        tutor_response = await tutor_agent.answer(
            request.query,
            context=merged_context,
        )
        answer = tutor_response.answer
        sources = tutor_response.sources
        related_questions = tutor_response.related_questions

    # 记录助手回复到短期和长期记忆
    await session_manager.add_message(
        session_id,
        role="assistant",
        content=answer[:500],  # 只存储摘要
        metadata={"agent": agent_type}
    )
    await memory_service.add_conversation(
        user_id=user_id,
        session_id=session_id,
        role="assistant",
        content=answer,
        exam_type=merged_context.get("exam_type"),
    )

    return ChatResponse(
        answer=answer,
        intent=intent.value,
        sources=sources,
        related_questions=related_questions,
    )


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    user: Optional[TokenData] = Depends(get_current_user_optional),
    router_agent: RouterAgent = Depends(get_router_agent),
    tutor_agent: TutorAgent = Depends(get_tutor_agent),
    vocab_agent: VocabAgent = Depends(get_vocab_agent),
    planner_agent: PlannerAgent = Depends(get_planner_agent),
):
    """
    流式问答（SSE）+ 多轮对话记忆 + 长期向量记忆
    """
    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            # 获取记忆服务
            session_manager = await get_session_manager()
            memory_service = await get_memory_service()
            hot_cache = await get_hot_question_cache()

            # 生成或使用现有 session_id
            session_id = request.session_id or "default"
            user_id = user.user_id if user else None

            # 获取记忆上下文（短期+长期）
            memory_context = await memory_service.get_memory_context(
                query=request.query,
                session_manager=session_manager,
                session_id=session_id,
                user_id=user_id,
                include_long_term=True,
            )

            # 合并上下文
            merged_context = request.context or {}
            merged_context.update(memory_context.session_context)
            merged_context["memory_context"] = memory_context.summary

            # 检查热门问题缓存
            cached_answer = await hot_cache.get_answer(request.query)
            if cached_answer:
                yield f"data: {json.dumps({'type': 'intent', 'data': {'intent': 'cached', 'agent': 'cache'}})}\n\n"
                yield f"data: {json.dumps({'type': 'content', 'data': cached_answer})}\n\n"
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                return

            # 发送意图识别结果
            route_result = await router_agent.route(request.query, merged_context)
            yield f"data: {json.dumps({'type': 'intent', 'data': {'intent': route_result['intent'].value, 'agent': route_result['agent']}})}\n\n"

            agent_type = route_result["agent"]

            # 记录用户消息到短期和长期记忆
            await session_manager.add_message(
                session_id,
                role="user",
                content=request.query,
                metadata={"intent": route_result["intent"].value}
            )
            await memory_service.add_conversation(
                user_id=user_id,
                session_id=session_id,
                role="user",
                content=request.query,
                exam_type=merged_context.get("exam_type"),
            )

            # 收集完整回复用于缓存和记忆
            full_response = ""

            if agent_type == "vocab":
                # 词汇查询
                word = route_result["entities"].get("keyword", request.query)
                vocab_entry = await vocab_agent.lookup(word)

                # 流式输出
                answer_parts = [
                    f"**{vocab_entry.word}**",
                    f" {vocab_entry.phonetic or ''}\n\n",
                    vocab_entry.meaning,
                ]

                for part in answer_parts:
                    full_response += part
                    yield f"data: {json.dumps({'type': 'content', 'data': part})}\n\n"
                    await asyncio.sleep(0.02)

                if vocab_entry.examples:
                    examples_text = "\n\n**例句:**\n"
                    full_response += examples_text
                    yield f"data: {json.dumps({'type': 'content', 'data': examples_text})}\n\n"
                    for ex in vocab_entry.examples[:3]:
                        ex_line = f"- {ex}\n"
                        full_response += ex_line
                        yield f"data: {json.dumps({'type': 'content', 'data': ex_line})}\n\n"

                # 更新会话上下文
                await session_manager.update_context(
                    session_id,
                    recent_topic=f"词汇查询: {word}"
                )

            elif agent_type == "planner":
                # 学习规划
                entities = route_result["entities"]
                exam_type = "雅思"
                target_score = "7.0"

                query_lower = request.query.lower()
                if "考研" in query_lower:
                    exam_type = "考研"
                    target_score = "70"
                elif "托福" in query_lower:
                    exam_type = "托福"
                    target_score = "100"
                elif "雅思" in query_lower:
                    exam_type = "雅思"
                    target_score = "7.0"

                import re
                score_match = re.search(r'(\d+\.?\d*)\s*分', request.query)
                if score_match:
                    target_score = score_match.group(1)

                # 生成完整计划
                full_answer = await planner_agent.generate_study_plan(
                    request.query,
                    exam_type=exam_type,
                    target_score=target_score
                )

                # 流式输出
                for char in full_answer:
                    full_response += char
                    yield f"data: {json.dumps({'type': 'content', 'data': char})}\n\n"
                    await asyncio.sleep(0.01)

                # 更新会话上下文
                await session_manager.update_context(
                    session_id,
                    exam_type=exam_type.lower(),
                    recent_topic=f"学习规划: {exam_type}"
                )

            else:
                # Tutor Agent 流式回答
                async for chunk in tutor_agent.stream_answer(
                    request.query,
                    context=merged_context,
                ):
                    full_response += chunk
                    yield f"data: {json.dumps({'type': 'content', 'data': chunk})}\n\n"
                    await asyncio.sleep(0.01)

            # 记录助手回复到短期和长期记忆
            await session_manager.add_message(
                session_id,
                role="assistant",
                content=full_response[:500],  # 只存储摘要
                metadata={"agent": agent_type}
            )
            await memory_service.add_conversation(
                user_id=user_id,
                session_id=session_id,
                role="assistant",
                content=full_response,
                exam_type=merged_context.get("exam_type"),
            )

            # 增加问题热度
            await hot_cache.increment_score(request.query)

            # 缓存热门问题答案（如果问题足够通用）
            if len(request.query) < 50:
                await hot_cache.set_answer(request.query, full_response, ttl=1800)

            # 发送结束信号
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            import traceback
            error_detail = f"{str(e)}\n{traceback.format_exc()}"
            yield f"data: {json.dumps({'type': 'error', 'data': error_detail})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/history/{session_id}")
async def get_chat_history(
    session_id: str,
    user: TokenData = Depends(get_current_user_optional),
):
    """获取会话历史"""
    session_manager = await get_session_manager()
    session = await session_manager.get_session(session_id)

    if session is None:
        return {
            "session_id": session_id,
            "messages": [],
        }

    return {
        "session_id": session_id,
        "exam_type": session.exam_type,
        "recent_topic": session.recent_topic,
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "timestamp": m.timestamp,
            }
            for m in session.messages
        ],
    }


@router.delete("/history/{session_id}")
async def delete_chat_history(
    session_id: str,
    user: TokenData = Depends(get_current_user_optional),
):
    """删除会话历史"""
    session_manager = await get_session_manager()
    await session_manager.delete_session(session_id)
    return {"message": "success"}


@router.get("/memory/stats")
async def get_memory_stats(
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取长期记忆统计信息"""
    memory_service = await get_memory_service()
    user_id = user.user_id if user else None
    stats = memory_service.get_memory_stats(user_id)
    return {
        "user_id": user_id,
        "stats": stats,
    }


@router.get("/memory/search")
async def search_memories(
    query: str,
    top_k: int = 5,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """检索相关长期记忆"""
    memory_service = await get_memory_service()
    user_id = user.user_id if user else None

    memories = await memory_service.retrieve_relevant_memories(
        query=query,
        user_id=user_id,
        top_k=top_k,
    )

    return {
        "query": query,
        "memories": [
            {
                "id": m["id"],
                "content": m["content"][:200],
                "relevance": m["relevance"],
                "metadata": m["metadata"],
            }
            for m in memories
        ],
    }


@router.delete("/memory/clear")
async def clear_user_memories(
    user: TokenData = Depends(get_current_user_optional),
):
    """清除用户长期记忆"""
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="需要登录才能清除记忆",
        )

    memory_service = await get_memory_service()
    from src.services.memory.conversation_memory import get_memory_store
    memory_store = get_memory_store()

    success = await memory_store.clear_user_memories(user.user_id)

    if success:
        return {"message": "记忆已清除"}
    else:
        return {"message": "清除失败"}
