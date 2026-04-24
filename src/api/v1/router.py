"""
API v1 路由聚合
"""
from fastapi import APIRouter

from src.api.v1 import chat, documents_qa, users, learning, news

api_router = APIRouter()

# 注册子路由
api_router.include_router(chat.router)
api_router.include_router(documents_qa.router)
api_router.include_router(users.router)
api_router.include_router(learning.router)
api_router.include_router(news.router)
