"""
对话记忆向量存储模块
实现对话历史的向量化和语义检索
"""
import hashlib
import time
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any
from pathlib import Path

from src.core.config import settings


@dataclass
class ConversationMemory:
    """对话记忆条目"""
    id: str                          # 唯一ID
    user_id: Optional[int]           # 用户ID
    session_id: str                  # 会话ID
    role: str                        # user/assistant
    content: str                     # 对话内容
    summary: Optional[str] = None    # 内容摘要（用于长对话）
    topics: List[str] = None         # 涉及的主题
    exam_type: Optional[str] = None  # 考试类型
    timestamp: float = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.topics is None:
            self.topics = []
        if self.metadata is None:
            self.metadata = {}


class ConversationMemoryStore:
    """对话记忆向量存储"""

    def __init__(self, persist_dir: str = "data/memory_db"):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        # 延迟初始化
        self._client = None
        self._collection = None
        self._embedding_func = None

    def _initialize(self):
        """延迟初始化"""
        if self._client is not None:
            return

        try:
            import chromadb
            from chromadb.utils import embedding_functions

            # 初始化 ChromaDB 客户端
            self._client = chromadb.Client(chromadb.Settings(
                persist_directory=str(self.persist_dir),
                anonymized_telemetry=False,
            ))

            # 使用默认 embedding 函数
            self._embedding_func = embedding_functions.DefaultEmbeddingFunction()

            # 获取或创建对话记忆集合
            self._collection = self._client.get_or_create_collection(
                name="conversation_memories",
                metadata={"description": "用户对话长期记忆存储"}
            )
            print("对话记忆向量存储初始化完成")
        except Exception as e:
            print(f"警告: 对话记忆存储初始化失败: {e}")
            self._client = None
            self._collection = None

    def _generate_id(self, user_id: int, session_id: str, timestamp: float) -> str:
        """生成唯一ID"""
        content = f"{user_id}_{session_id}_{timestamp}"
        return hashlib.md5(content.encode()).hexdigest()[:16]

    def _extract_topics(self, content: str) -> List[str]:
        """从内容中提取主题关键词"""
        # 简单的关键词提取
        topics = []
        keywords_map = {
            "阅读": "阅读理解",
            "听力": "听力",
            "写作": "写作",
            "口语": "口语",
            "翻译": "翻译",
            "虚拟语气": "语法",
            "时态": "语法",
            "从句": "语法",
            "词汇": "词汇",
            "单词": "词汇",
            "考研": "考研",
            "雅思": "雅思",
            "托福": "托福",
            "计划": "学习规划",
            "备考": "备考策略",
        }

        content_lower = content.lower()
        for keyword, topic in keywords_map.items():
            if keyword in content_lower and topic not in topics:
                topics.append(topic)

        return topics[:5]  # 最多5个主题

    async def add_memory(
        self,
        user_id: Optional[int],
        session_id: str,
        role: str,
        content: str,
        exam_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[str]:
        """
        添加对话记忆

        Args:
            user_id: 用户ID（None表示匿名用户）
            session_id: 会话ID
            role: 角色（user/assistant）
            content: 对话内容
            exam_type: 考试类型
            metadata: 额外元数据

        Returns:
            str: 记忆ID
        """
        self._initialize()

        if self._collection is None:
            return None

        try:
            timestamp = time.time()
            memory_id = self._generate_id(user_id or 0, session_id, timestamp)
            topics = self._extract_topics(content)

            # 对于长内容，生成摘要
            summary = None
            if len(content) > 500:
                summary = content[:200] + "..."

            # 准备元数据
            mem_metadata = {
                "user_id": user_id or 0,
                "session_id": session_id,
                "role": role,
                "exam_type": exam_type or "unknown",
                "topics": ",".join(topics),
                "timestamp": timestamp,
                "content_length": len(content),
            }
            if metadata:
                mem_metadata.update(metadata)

            # 生成向量并存储
            import asyncio
            embeddings = await asyncio.to_thread(
                self._embedding_func,
                [content]
            )

            self._collection.add(
                ids=[memory_id],
                documents=[content],
                embeddings=[embeddings[0].tolist()],
                metadatas=[mem_metadata],
            )

            return memory_id

        except Exception as e:
            print(f"添加对话记忆失败: {e}")
            return None

    async def search_memories(
        self,
        query: str,
        user_id: Optional[int] = None,
        exam_type: Optional[str] = None,
        top_k: int = 5,
        min_relevance: float = 0.3,
    ) -> List[Dict[str, Any]]:
        """
        语义检索对话记忆

        Args:
            query: 查询文本
            user_id: 用户ID（限定搜索范围）
            exam_type: 考试类型（限定搜索范围）
            top_k: 返回数量
            min_relevance: 最小相关度阈值

        Returns:
            List[Dict]: 相关对话记忆列表
        """
        self._initialize()

        if self._collection is None:
            return []

        try:
            import asyncio

            # 生成查询向量
            query_embedding = await asyncio.to_thread(
                self._embedding_func,
                [query]
            )

            # 构建过滤条件
            where_filter = None
            if user_id is not None:
                where_filter = {"user_id": user_id}

            # 执行搜索
            results = await asyncio.to_thread(
                self._collection.query,
                query_embeddings=[query_embedding[0].tolist()],
                n_results=top_k,
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )

            # 解析结果
            memories = []
            if results and results["ids"] and results["ids"][0]:
                for i, doc_id in enumerate(results["ids"][0]):
                    distance = results["distances"][0][i] if results["distances"] else 0
                    # 转换距离为相似度
                    relevance = 1 - distance

                    if relevance < min_relevance:
                        continue

                    memory = {
                        "id": doc_id,
                        "content": results["documents"][0][i] if results["documents"] else "",
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "relevance": relevance,
                    }
                    memories.append(memory)

            return memories

        except Exception as e:
            print(f"检索对话记忆失败: {e}")
            return []

    async def get_recent_memories(
        self,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        获取最近的对话记忆

        Args:
            user_id: 用户ID
            session_id: 会话ID
            limit: 返回数量

        Returns:
            List[Dict]: 最近的对话记忆
        """
        self._initialize()

        if self._collection is None:
            return []

        try:
            import asyncio

            # 构建过滤条件
            where_filter = None
            if user_id is not None:
                where_filter = {"user_id": user_id}
            elif session_id is not None:
                where_filter = {"session_id": session_id}

            # 获取所有匹配的记录
            results = await asyncio.to_thread(
                self._collection.get,
                where=where_filter,
                limit=limit * 2,  # 多取一些，后面按时间排序
                include=["documents", "metadatas"],
            )

            if not results or not results["ids"]:
                return []

            # 按时间排序
            memories = []
            for i, doc_id in enumerate(results["ids"]):
                metadata = results["metadatas"][i] if results["metadatas"] else {}
                memories.append({
                    "id": doc_id,
                    "content": results["documents"][i] if results["documents"] else "",
                    "metadata": metadata,
                    "timestamp": metadata.get("timestamp", 0),
                })

            # 按时间降序排序
            memories.sort(key=lambda x: x["timestamp"], reverse=True)

            return memories[:limit]

        except Exception as e:
            print(f"获取最近记忆失败: {e}")
            return []

    def get_memory_count(self, user_id: Optional[int] = None) -> int:
        """获取记忆数量"""
        self._initialize()

        if self._collection is None:
            return 0

        try:
            if user_id is not None:
                # 获取特定用户的记忆数量
                results = self._collection.get(
                    where={"user_id": user_id},
                    limit=10000,
                )
                return len(results["ids"]) if results["ids"] else 0
            else:
                return self._collection.count()
        except Exception:
            return 0

    async def clear_user_memories(self, user_id: int) -> bool:
        """清除用户的所有记忆"""
        self._initialize()

        if self._collection is None:
            return False

        try:
            import asyncio

            # 获取用户所有记忆ID
            results = await asyncio.to_thread(
                self._collection.get,
                where={"user_id": user_id},
            )

            if results["ids"]:
                await asyncio.to_thread(
                    self._collection.delete,
                    ids=results["ids"],
                )

            return True
        except Exception as e:
            print(f"清除用户记忆失败: {e}")
            return False


# 全局实例
_memory_store: Optional[ConversationMemoryStore] = None


def get_memory_store() -> ConversationMemoryStore:
    """获取对话记忆存储实例"""
    global _memory_store
    if _memory_store is None:
        _memory_store = ConversationMemoryStore()
    return _memory_store
