"""
文档模型
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List

from sqlmodel import Field, Relationship, SQLModel


class DocumentType(str, Enum):
    """文档类型"""
    PDF = "pdf"
    AUDIO = "audio"
    IMAGE = "image"
    TEXT = "text"


class QuestionType(str, Enum):
    """题目类型"""
    READING = "reading"       # 阅读理解
    LISTENING = "listening"   # 听力
    WRITING = "writing"       # 写作
    TRANSLATION = "translation"  # 翻译
    VOCABULARY = "vocabulary"  # 词汇
    GRAMMAR = "grammar"       # 语法
    CLOZE = "cloze"           # 完形填空


class ExamType(str, Enum):
    """考试类型"""
    KAOYAN = "kaoyan"         # 考研
    TOEFL = "toefl"           # 托福
    IELTS = "ielts"           # 雅思


class DifficultyLevel(str, Enum):
    """难度等级"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class DocumentBase(SQLModel):
    """文档基础模型"""
    title: str = Field(max_length=255)
    source: str = Field(max_length=100)  # 来源：真题/模拟/教材
    exam_type: ExamType = Field(default=ExamType.KAOYAN)
    year: Optional[int] = Field(default=None)  # 年份
    question_type: Optional[QuestionType] = Field(default=None)
    difficulty: DifficultyLevel = Field(default=DifficultyLevel.MEDIUM)
    tags: Optional[str] = Field(default=None, max_length=500)  # JSON 格式标签


class Document(DocumentBase, table=True):
    """文档表"""
    __tablename__ = "documents"

    id: Optional[int] = Field(default=None, primary_key=True)
    file_path: str = Field(max_length=500)
    file_type: DocumentType = Field(default=DocumentType.PDF)
    file_size: int = Field(default=0)
    content_hash: str = Field(max_length=64, index=True)  # 内容哈希，用于去重

    # 解析状态
    is_parsed: bool = Field(default=False)
    parse_error: Optional[str] = Field(default=None, max_length=500)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    chunks: List["KnowledgeChunk"] = Relationship(back_populates="document")


class KnowledgeChunk(SQLModel, table=True):
    """知识块表 - 向量存储关联"""
    __tablename__ = "knowledge_chunks"

    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: int = Field(foreign_key="documents.id", index=True)

    # 内容
    content: str  # 文本内容
    chunk_index: int  # 块索引
    char_start: int  # 起始字符位置
    char_end: int  # 结束字符位置

    # 元数据
    page_number: Optional[int] = Field(default=None)
    section_title: Optional[str] = Field(default=None, max_length=255)
    is_table: bool = Field(default=False)  # 是否为表格
    is_formula: bool = Field(default=False)  # 是否包含公式
    table_markdown: Optional[str] = Field(default=None)  # 表格 Markdown
    formula_latex: Optional[str] = Field(default=None)  # 公式 LaTeX

    # 向量信息
    vector_id: Optional[str] = Field(default=None, max_length=100)  # Milvus ID
    embedding_status: str = Field(default="pending")  # pending/done/failed

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关联
    document: Optional[Document] = Relationship(back_populates="chunks")


class DocumentCreate(DocumentBase):
    """文档创建模型"""
    file_path: str
    file_type: DocumentType = DocumentType.PDF


class DocumentRead(DocumentBase):
    """文档读取模型"""
    id: int
    file_path: str
    file_type: DocumentType
    file_size: int
    is_parsed: bool
    created_at: datetime
