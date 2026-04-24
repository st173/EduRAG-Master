"""
数据库初始化脚本
创建所有表结构
"""
import sys
import os
sys.stdout.reconfigure(encoding='utf-8')

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from sqlmodel import SQLModel, create_engine
from src.core.config import settings

# 导入所有模型
from src.models.user import User
from src.models.document import Document, KnowledgeChunk
from src.models.chat import ChatSession, ChatMessage
from src.models.learning import KnowledgePoint, UserMistake, LearningRecord, UserKnowledgeProgress


def init_database():
    """初始化数据库"""
    print("=" * 50)
    print("初始化 EduRAG-Master 数据库")
    print("=" * 50)

    # 创建数据目录
    os.makedirs(os.path.join(project_root, "data"), exist_ok=True)

    # 创建数据库引擎
    db_path = settings.database_url.replace("sqlite+aiosqlite:///", "")
    print(f"\n数据库路径: {db_path}")

    # 使用同步引擎创建表
    sync_url = settings.database_url.replace("+aiosqlite", "")
    engine = create_engine(sync_url, echo=False)

    print("\n正在创建表...")
    SQLModel.metadata.create_all(engine)

    print("\n已创建的表:")
    for table in SQLModel.metadata.tables:
        print(f"  - {table}")

    # 添加初始数据
    print("\n添加初始数据...")
    from sqlmodel import Session

    with Session(engine) as session:
        # 添加知识点
        knowledge_points = [
            KnowledgePoint(name="虚拟语气", category="语法", description="表示假设或非真实情况的动词形式"),
            KnowledgePoint(name="倒装句", category="语法", description="谓语动词置于主语之前的句式"),
            KnowledgePoint(name="定语从句", category="语法", description="修饰名词或代词的从句"),
            KnowledgePoint(name="阅读理解", category="技巧", description="考研英语阅读理解解题技巧"),
            KnowledgePoint(name="听力技巧", category="技巧", description="听力理解和笔记方法"),
        ]

        for kp in knowledge_points:
            existing = session.exec(
                SQLModel.metadata.tables['knowledge_points'].select().where(
                    SQLModel.metadata.tables['knowledge_points'].c.name == kp.name
                )
            ).first()
            if not existing:
                session.add(kp)

        session.commit()
        print("  - 已添加 5 个知识点")

    print("\n" + "=" * 50)
    print("数据库初始化完成!")
    print("=" * 50)


if __name__ == "__main__":
    init_database()
