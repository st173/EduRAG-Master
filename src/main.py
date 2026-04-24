"""
EduRAG-Master 主应用入口
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html

from src.core.config import settings
from src.core.exceptions import EduRAGException, edurag_exception_handler
from src.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    # 启动时初始化
    print(f"[START] {settings.app_name} v{settings.app_version} 启动中...")

    # 初始化检索器（预热）
    # from src.api.deps import get_retriever
    # await get_retriever()

    yield

    # 关闭时清理
    print(f"[STOP] {settings.app_name} 关闭中...")


# 创建应用
app = FastAPI(
    title="小予乐",
    description="""
## 小予乐 - 智能备考辅导系统

面向考研、托福、雅思备考的垂直领域智能辅导系统。

### 核心功能
- 🎯 真题解析与知识点讲解
- 📚 词汇查询与记忆辅导
- 📊 学习规划与进度追踪
- 🔄 错题分析与复习提醒

### 技术特点
- 混合检索（BM25 + Vector + Rerank）
- 多 Agent 编排
- 流式输出（SSE）
- 引用溯源
    """,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
app.add_exception_handler(EduRAGException, edurag_exception_handler)

# 注册路由
app.include_router(api_router, prefix="/api/v1")


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }


# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"Welcome to {settings.app_name}",
        "docs": "/docs",
        "health": "/health",
    }


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    import traceback
    return JSONResponse(
        status_code=500,
        content={
            "code": "INTERNAL_ERROR",
            "message": "内部服务器错误",
            "detail": str(exc) if settings.debug else "",
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
