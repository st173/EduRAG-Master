"""
测试本地 Embedding
"""
import asyncio
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, "F:/RAG知识问答系统/EduRAG-Master")

from src.services.retrieval.embedder import Embedder


async def test_local_embedding():
    print("=" * 50)
    print("测试本地 Embedding 模型")
    print("=" * 50)

    embedder = Embedder()

    # 测试生成向量
    texts = [
        "这是一个测试句子",
        "Python是一种编程语言",
        "机器学习是人工智能的分支",
    ]

    print("\n正在生成向量...")
    embeddings = await embedder.embed(texts)

    print(f"\n生成了 {len(embeddings)} 个向量")
    print(f"向量维度: {len(embeddings[0])}")

    # 测试相似度
    sim = embedder.similarity(embeddings[0], embeddings[1])
    print(f"\n句子1和句子2的相似度: {sim:.4f}")

    sim = embedder.similarity(embeddings[1], embeddings[2])
    print(f"句子2和句子3的相似度: {sim:.4f}")

    print("\n测试完成!")


if __name__ == "__main__":
    asyncio.run(test_local_embedding())
