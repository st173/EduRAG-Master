"""
用户模型
"""
from datetime import datetime
from typing import Optional, List

from sqlmodel import Field, Relationship, SQLModel


class UserBase(SQLModel):
    """用户基础模型"""
    username: str = Field(unique=True, index=True, max_length=50)
    email: str = Field(unique=True, index=True, max_length=100)
    nickname: Optional[str] = Field(default=None, max_length=50)
    avatar: Optional[str] = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    is_vip: bool = Field(default=False)
    vip_expire_at: Optional[datetime] = Field(default=None)


class User(UserBase, table=True):
    """用户表"""
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    chat_sessions: List["ChatSession"] = Relationship(back_populates="user")
    mistakes: List["UserMistake"] = Relationship(back_populates="user")
    learning_records: List["LearningRecord"] = Relationship(back_populates="user")


class UserCreate(SQLModel):
    """用户创建模型"""
    username: str = Field(max_length=50)
    email: str = Field(max_length=100)
    password: str = Field(min_length=6, max_length=50)
    nickname: Optional[str] = Field(default=None, max_length=50)


class UserUpdate(SQLModel):
    """用户更新模型"""
    nickname: Optional[str] = Field(default=None, max_length=50)
    avatar: Optional[str] = Field(default=None, max_length=255)


class UserRead(UserBase):
    """用户读取模型"""
    id: int
    created_at: datetime
    updated_at: datetime
