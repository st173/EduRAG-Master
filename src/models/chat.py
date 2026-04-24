"""
会话模型
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List

from sqlmodel import Field, Relationship, SQLModel


class MessageRole(str, Enum):
    """消息角色"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class IntentType(str, Enum):
    """意图类型"""
    QUESTION_SEARCH = "question_search"     # 真题检索
    VOCAB_QUERY = "vocab_query"             # 词汇查询
    KNOWLEDGE_EXPLAIN = "knowledge_explain"  # 知识点讲解
    LEARNING_PLAN = "learning_plan"         # 学习规划
    MISTAKE_ANALYSIS = "mistake_analysis"    # 错题分析
    GENERAL_CHAT = "general_chat"           # 通用对话


class ChatSessionBase(SQLModel):
    """会话基础模型"""
    title: Optional[str] = Field(default=None, max_length=255)


class ChatSession(ChatSessionBase, table=True):
    """会话表"""
    __tablename__ = "chat_sessions"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    user: Optional["User"] = Relationship(back_populates="chat_sessions")
    messages: List["ChatMessage"] = Relationship(back_populates="session")


class ChatMessage(SQLModel, table=True):
    """聊天消息表"""
    __tablename__ = "chat_messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="chat_sessions.id", index=True)

    role: MessageRole
    content: str
    intent: Optional[IntentType] = Field(default=None)

    # 引用溯源
    source_chunks: Optional[str] = Field(default=None)  # JSON 格式的引用块 ID 列表
    source_documents: Optional[str] = Field(default=None)  # JSON 格式的文档来源

    # Agent 信息
    agent_type: Optional[str] = Field(default=None, max_length=50)
    confidence_score: Optional[float] = Field(default=None)

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    session: Optional[ChatSession] = Relationship(back_populates="messages")


class ChatSessionRead(ChatSessionBase):
    """会话读取模型"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    message_count: int = 0


class ChatMessageCreate(SQLModel):
    """消息创建模型"""
    content: str
    session_id: Optional[int] = None


class ChatMessageRead(SQLModel):
    """消息读取模型"""
    id: int
    session_id: int
    role: MessageRole
    content: str
    intent: Optional[IntentType]
    source_chunks: Optional[str]
    created_at: datetime
