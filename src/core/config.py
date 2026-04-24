"""
EduRAG-Master 配置管理
使用 Pydantic Settings 管理所有配置项
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # 应用基础配置
    app_name: str = "EduRAG-Master"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"

    # API 服务配置
    host: str = "0.0.0.0"
    port: int = 8000

    # 智谱 API 配置（中转站）
    api_key: str = Field(default="", description="智谱 API Key")
    base_url: str = Field(
        default="https://api.svips.org/v1",
        description="API 基础 URL"
    )
    model_name: str = Field(default="GLM-5", description="模型名称")
    embedding_model: str = Field(default="embedding-3", description="Embedding 模型")

    # LLM 参数
    temperature: float = 0.7
    max_tokens: int = 4096
    stream_timeout: int = 60

    # Milvus 向量数据库配置
    milvus_host: str = "localhost"
    milvus_port: int = 19530
    milvus_collection: str = "edurag_knowledge"
    milvus_user: str = ""
    milvus_password: str = ""

    # Redis 配置
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None

    # 数据库配置
    database_url: str = "sqlite+aiosqlite:///./edurag.db"

    # Embedding 配置
    embedding_dim: int = 1024
    embedding_batch_size: int = 32

    # 检索配置
    retrieval_top_k: int = 10
    rerank_top_k: int = 5
    bm25_weight: float = 0.3
    vector_weight: float = 0.7

    # 限流配置
    rate_limit_requests: int = 100
    rate_limit_window: int = 60
    vip_rate_limit_requests: int = 500

    # 缓存配置
    cache_ttl: int = 3600
    embedding_cache_ttl: int = 86400

    # 文档解析配置
    max_file_size: int = 50 * 1024 * 1024
    chunk_size: int = 512
    chunk_overlap: int = 50

    # Mathpix API（公式识别）
    mathpix_app_id: Optional[str] = None
    mathpix_app_key: Optional[str] = None

    # Whisper 配置
    whisper_model: str = "base"
    whisper_device: str = "cpu"

    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/edurag.log"

    @field_validator("database_url", mode="before")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if not v:
            return "sqlite+aiosqlite:///./edurag.db"
        return v

    @property
    def llm_config(self) -> dict:
        """获取 LLM 配置"""
        return {
            "api_key": self.api_key,
            "base_url": self.base_url,
            "model": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }

    @property
    def milvus_config(self) -> dict:
        """获取 Milvus 配置"""
        return {
            "host": self.milvus_host,
            "port": self.milvus_port,
            "collection": self.milvus_collection,
            "user": self.milvus_user,
            "password": self.milvus_password,
        }

    @property
    def redis_config(self) -> dict:
        """获取 Redis 配置"""
        config = {
            "host": self.redis_host,
            "port": self.redis_port,
            "db": self.redis_db,
        }
        if self.redis_password:
            config["password"] = self.redis_password
        return config


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


settings = get_settings()
