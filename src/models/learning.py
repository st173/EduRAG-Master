"""
学习记录模型
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List

from sqlmodel import Field, Relationship, SQLModel


class MasteryLevel(str, Enum):
    """掌握程度"""
    UNKNOWN = "unknown"       # 未掌握
    FAMILIAR = "familiar"     # 熟悉
    MASTERED = "mastered"     # 掌握


class KnowledgePointBase(SQLModel):
    """知识点基础模型"""
    name: str = Field(max_length=100, unique=True, index=True)
    category: str = Field(max_length=50)  # 分类：语法/词汇/阅读技巧等
    description: Optional[str] = Field(default=None, max_length=500)
    parent_id: Optional[int] = Field(default=None)  # 父知识点 ID


class KnowledgePoint(KnowledgePointBase, table=True):
    """知识点表"""
    __tablename__ = "knowledge_points"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    mistakes: List["UserMistake"] = Relationship(back_populates="knowledge_point")


class UserMistakeBase(SQLModel):
    """错题基础模型"""
    question_content: str  # 题目内容
    user_answer: str  # 用户答案
    correct_answer: str  # 正确答案
    explanation: Optional[str] = Field(default=None)  # 解析


class UserMistake(UserMistakeBase, table=True):
    """错题记录表"""
    __tablename__ = "user_mistakes"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    knowledge_point_id: Optional[int] = Field(
        default=None,
        foreign_key="knowledge_points.id",
        index=True,
    )
    document_id: Optional[int] = Field(
        default=None,
        foreign_key="documents.id",
        index=True,
    )

    # 复习记录
    review_count: int = Field(default=0)
    last_review_at: Optional[datetime] = Field(default=None)
    next_review_at: Optional[datetime] = Field(default=None)  # 遗忘曲线推送

    # SM-2 算法参数
    easiness_factor: float = Field(default=2.5)
    interval: int = Field(default=1)  # 复习间隔（天）

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    user: Optional["User"] = Relationship(back_populates="mistakes")
    knowledge_point: Optional[KnowledgePoint] = Relationship(back_populates="mistakes")


class LearningRecord(SQLModel, table=True):
    """学习记录表"""
    __tablename__ = "learning_records"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)

    # 学习统计
    study_date: datetime = Field(index=True)
    study_duration: int = Field(default=0)  # 学习时长（分钟）
    questions_answered: int = Field(default=0)  # 答题数
    correct_count: int = Field(default=0)  # 正确数
    new_mistakes: int = Field(default=0)  # 新增错题数
    reviewed_mistakes: int = Field(default=0)  # 复习错题数

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    user: Optional["User"] = Relationship(back_populates="learning_records")


class UserKnowledgeProgress(SQLModel, table=True):
    """用户知识点进度表"""
    __tablename__ = "user_knowledge_progress"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    knowledge_point_id: int = Field(foreign_key="knowledge_points.id", index=True)

    mastery_level: MasteryLevel = Field(default=MasteryLevel.UNKNOWN)
    practice_count: int = Field(default=0)
    correct_count: int = Field(default=0)

    first_practice_at: Optional[datetime] = Field(default=None)
    last_practice_at: Optional[datetime] = Field(default=None)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MistakeCreate(SQLModel):
    """错题创建模型"""
    question_content: str
    user_answer: str
    correct_answer: str
    explanation: Optional[str] = None
    knowledge_point_id: Optional[int] = None


class LearningStats(SQLModel):
    """学习统计模型"""
    total_questions: int = 0
    correct_rate: float = 0.0
    total_study_time: int = 0  # 分钟
    total_mistakes: int = 0
    mastered_points: int = 0
    weak_points: List[str] = []
