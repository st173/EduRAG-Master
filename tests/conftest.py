"""
pytest 配置
"""
import asyncio
import pytest
from typing import Generator

import pytest_asyncio


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def mock_settings():
    """模拟配置"""
    from src.core.config import Settings

    return Settings(
        api_key="test-key",
        base_url="https://api.test.com/v1",
        model_name="test-model",
        milvus_host="localhost",
        milvus_port=19530,
        redis_host="localhost",
        redis_port=6379,
    )


@pytest.fixture
def mock_llm_response():
    """模拟 LLM 响应"""
    return {
        "choices": [
            {
                "message": {
                    "content": "这是一个测试回答"
                }
            }
        ]
    }
