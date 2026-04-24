"""
异步任务定义
文档入库、向量更新、复习提醒
"""
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any

from arq import create_pool
from arq.connections import RedisSettings

from src.core.config import settings


async def startup(ctx):
    """任务启动时执行"""
    print("Worker 启动...")


async def shutdown(ctx):
    """任务关闭时执行"""
    print("Worker 关闭...")


async def parse_document_task(
    ctx: dict,
    file_path: str,
    doc_id: str,
    exam_type: str,
    year: Optional[int] = None,
):
    """
    文档解析任务

    Args:
        file_path: 文件路径
        doc_id: 文档 ID
        exam_type: 考试类型
        year: 年份
    """
    from src.services.parsing.pdf_parser import PDFParser
    from src.services.parsing.audio_parser import AudioParser

    print(f"开始解析文档: {file_path}")

    try:
        # 判断文件类型
        if file_path.endswith(".pdf"):
            parser = PDFParser()
            result = await parser.parse_with_tables(file_path)
        elif file_path.endswith((".mp3", ".wav", ".m4a")):
            parser = AudioParser()
            result = await parser.transcribe(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_path}")

        # 更新数据库状态
        # TODO: 更新 Document 记录

        # 触发向量化任务
        await enqueue_embedding_task(doc_id, result)

        print(f"文档解析完成: {doc_id}")
        return {"status": "success", "doc_id": doc_id}

    except Exception as e:
        print(f"文档解析失败: {e}")
        return {"status": "failed", "doc_id": doc_id, "error": str(e)}


async def enqueue_embedding_task(doc_id: str, parsed_result: Any):
    """将文档加入向量化队列"""
    redis = await create_pool(
        RedisSettings(
            host=settings.redis_host,
            port=settings.redis_port,
        )
    )

    await redis.enqueue_job(
        "embedding_task",
        doc_id,
        parsed_result,
    )


async def embedding_task(
    ctx: dict,
    doc_id: str,
    parsed_result: Any,
):
    """
    向量化任务

    Args:
        doc_id: 文档 ID
        parsed_result: 解析结果
    """
    from src.services.retrieval.hybrid import HybridRetriever
    from src.services.retrieval.embedder import Embedder

    print(f"开始向量化: {doc_id}")

    try:
        embedder = Embedder()
        retriever = HybridRetriever()

        # 提取文本块
        if hasattr(parsed_result, "chunks"):
            chunks = parsed_result.chunks
            documents = [chunk.content for chunk in chunks]
            doc_ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
        else:
            documents = [parsed_result.full_text]
            doc_ids = [doc_id]

        # 生成向量并存储
        await retriever.add_documents(documents, doc_ids)

        print(f"向量化完成: {doc_id}")
        return {"status": "success", "doc_id": doc_id}

    except Exception as e:
        print(f"向量化失败: {e}")
        return {"status": "failed", "doc_id": doc_id, "error": str(e)}


async def review_reminder_task(
    ctx: dict,
    user_id: int,
):
    """
    复习提醒任务

    Args:
        user_id: 用户 ID
    """
    print(f"发送复习提醒: user_{user_id}")

    # TODO: 查询用户需要复习的错题
    # TODO: 发送通知（邮件/推送）

    return {"status": "success", "user_id": user_id}


async def daily_stats_task(ctx: dict):
    """
    每日统计任务
    """
    print("执行每日统计...")

    # TODO: 统计用户学习数据
    # TODO: 更新排行榜
    # TODO: 清理过期缓存

    return {"status": "success", "date": datetime.now().isoformat()}


async def cleanup_task(ctx: dict):
    """
    清理任务
    """
    print("执行清理任务...")

    # TODO: 清理临时文件
    # TODO: 清理过期会话
    # TODO: 归档旧数据

    return {"status": "success"}


# Worker 配置
class WorkerSettings:
    """Worker 配置"""
    functions = [
        parse_document_task,
        embedding_task,
        review_reminder_task,
        daily_stats_task,
        cleanup_task,
    ]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings(
        host=settings.redis_host,
        port=settings.redis_port,
    )


async def enqueue_task(task_name: str, *args, **kwargs):
    """将任务加入队列"""
    redis = await create_pool(
        RedisSettings(
            host=settings.redis_host,
            port=settings.redis_port,
        )
    )

    await redis.enqueue_job(task_name, *args, **kwargs)
