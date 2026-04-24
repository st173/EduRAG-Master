"""
测试聊天 API
"""
import httpx
import sys
import json
sys.stdout.reconfigure(encoding='utf-8')

def test_chat():
    print("=" * 50)
    print("测试 EduRAG-Master 聊天 API")
    print("=" * 50)

    # 测试健康检查
    print("\n[1] 健康检查...")
    response = httpx.get("http://localhost:8000/health")
    print(f"    状态: {response.json()}")

    # 测试聊天
    print("\n[2] 聊天问答...")
    try:
        response = httpx.post(
            "http://localhost:8000/api/v1/chat/query",
            json={"query": "考研英语阅读理解怎么提高？"},
            timeout=60.0,
        )
        result = response.json()
        print(f"    意图: {result.get('intent')}")
        answer = result.get('answer', '')
        print(f"    回答长度: {len(answer)} 字符")
        print(f"    回答预览: {answer[:300]}...")
    except Exception as e:
        print(f"    错误: {e}")

    # 测试词汇查询
    print("\n[3] 词汇查询...")
    try:
        response = httpx.post(
            "http://localhost:8000/api/v1/chat/query",
            json={"query": "单词 'elaborate' 是什么意思？"},
            timeout=60.0,
        )
        result = response.json()
        print(f"    意图: {result.get('intent')}")
        answer = result.get('answer', '')
        print(f"    回答预览: {answer[:300]}...")
    except Exception as e:
        print(f"    错误: {e}")

    print("\n" + "=" * 50)
    print("测试完成!")
    print("\n访问 API 文档: http://localhost:8000/docs")


if __name__ == "__main__":
    test_chat()
