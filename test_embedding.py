"""
测试 Embedding 模型
"""
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

async def test_embedding_models():
    """测试可用的 Embedding 模型"""
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")

    client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    # 尝试不同的模型名称
    models_to_try = [
        "text-embedding-ada-002",
        "text-embedding-3-small",
        "text-embedding-3-large",
        "embedding-3",
        "GLM-5",
        "glm-4",
        "bge-large-zh",
        "bge-m3",
    ]

    print("测试可用的 Embedding 模型...\n")

    for model in models_to_try:
        try:
            response = await client.embeddings.create(
                model=model,
                input="测试文本",
            )
            dim = len(response.data[0].embedding)
            print(f"[OK] {model}: 维度 {dim}")
            return model  # 返回第一个成功的模型
        except Exception as e:
            print(f"[FAIL] {model}: {str(e)[:50]}")

    return None


if __name__ == "__main__":
    result = asyncio.run(test_embedding_models())
    if result:
        print(f"\n推荐使用: {result}")
    else:
        print("\n未找到可用的 Embedding 模型")
