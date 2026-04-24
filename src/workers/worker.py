"""
Worker 入口
"""
import asyncio

from arq import run_worker

from src.workers.tasks import WorkerSettings


def main():
    """启动 Worker"""
    print("启动 EduRAG Worker...")
    run_worker(WorkerSettings)


if __name__ == "__main__":
    main()
