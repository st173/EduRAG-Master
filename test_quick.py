import httpx
import sys
sys.stdout.reconfigure(encoding='utf-8')

def test():
    print("测试 API...")
    try:
        response = httpx.post(
            "http://localhost:8000/api/v1/chat/query",
            json={"query": "考研英语阅读理解怎么提高"},
            timeout=60.0,
        )
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text[:500]}...")
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    test()
