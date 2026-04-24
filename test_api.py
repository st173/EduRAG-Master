"""
测试 API 连接
"""
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
import sys

# 设置控制台编码
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

async def test_connection():
    """测试 API 连接"""
    print("=" * 50)
    print("EduRAG-Master API 连接测试")
    print("=" * 50)

    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    model_name = os.getenv("MODEL_NAME")

    print(f"\n配置信息:")
    print(f"  Base URL: {base_url}")
    print(f"  Model: {model_name}")
    print(f"  API Key: {api_key[:20]}...")

    client = AsyncOpenAI(
        api_key=api_key,
        base_url=base_url,
    )

    # 测试对话
    print("\n[1] 测试对话 API...")
    try:
        response = await client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": "你好，请用一句话介绍你自己"}],
            max_tokens=100,
        )
        content = response.choices[0].message.content
        print(f"    [OK] 对话成功!")
        print(f"    回复: {content[:80]}..." if len(content) > 80 else f"    回复: {content}")
    except Exception as e:
        print(f"    [FAIL] 对话失败: {e}")

    # 测试 Embedding
    print("\n[2] 测试 Embedding API...")
    try:
        embedding_model = os.getenv("EMBEDDING_MODEL", "embedding-3")
        response = await client.embeddings.create(
            model=embedding_model,
            input="这是一个测试文本",
        )
        dim = len(response.data[0].embedding)
        print(f"    [OK] Embedding 成功!")
        print(f"    向量维度: {dim}")
    except Exception as e:
        print(f"    [FAIL] Embedding 失败: {e}")

    print("\n" + "=" * 50)
    print("测试完成!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(test_connection())
