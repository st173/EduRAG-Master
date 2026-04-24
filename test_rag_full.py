"""
测试完整 RAG 功能
"""
import httpx
import sys
sys.stdout.reconfigure(encoding='utf-8')

def test_rag():
    print("=" * 60)
    print("测试 EduRAG-Master 完整 RAG 功能")
    print("=" * 60)

    base_url = "http://localhost:8000"

    # 测试健康检查
    print("\n[1] 健康检查...")
    response = httpx.get(f"{base_url}/health")
    print(f"    状态: {response.json()}")

    # 测试考研英语问题
    print("\n[2] 测试考研英语问题...")
    queries = [
        "考研英语阅读理解怎么提高？",
        "虚拟语气有哪些用法？",
        "定语从句怎么分析？",
    ]

    for query in queries:
        print(f"\n    问题: {query}")
        response = httpx.post(
            f"{base_url}/api/v1/chat/query",
            json={"query": query},
            timeout=60.0,
        )
        result = response.json()
        print(f"    意图: {result.get('intent')}")
        answer = result.get('answer', '')
        print(f"    回答: {answer[:300]}...")
        sources = result.get('sources', [])
        if sources:
            print(f"    来源数: {len(sources)}")

    # 测试托福问题
    print("\n[3] 测试托福问题...")
    response = httpx.post(
        f"{base_url}/api/v1/chat/query",
        json={"query": "托福听力怎么做笔记？"},
        timeout=60.0,
    )
    result = response.json()
    print(f"    意图: {result.get('intent')}")
    print(f"    回答: {result.get('answer', '')[:300]}...")

    # 测试雅思问题
    print("\n[4] 测试雅思问题...")
    response = httpx.post(
        f"{base_url}/api/v1/chat/query",
        json={"query": "雅思口语Part 1有哪些常见话题？"},
        timeout=60.0,
    )
    result = response.json()
    print(f"    意图: {result.get('intent')}")
    print(f"    回答: {result.get('answer', '')[:300]}...")

    # 测试词汇查询
    print("\n[5] 测试词汇查询...")
    response = httpx.post(
        f"{base_url}/api/v1/chat/query",
        json={"query": "单词 'elaborate' 是什么意思？"},
        timeout=60.0,
    )
    result = response.json()
    print(f"    意图: {result.get('intent')}")
    print(f"    回答: {result.get('answer', '')[:200]}...")

    print("\n" + "=" * 60)
    print("测试完成!")
    print(f"\n访问 API 文档: {base_url}/docs")
    print("=" * 60)


if __name__ == "__main__":
    test_rag()
