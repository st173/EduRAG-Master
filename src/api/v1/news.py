"""
新闻资讯 API
"""
from typing import Optional

from fastapi import APIRouter

from src.services.news_service import get_news_service

router = APIRouter(prefix="/news", tags=["news"])


@router.get("/")
async def get_news(category: Optional[str] = "all"):
    """
    获取最新资讯

    Args:
        category: 类别 (kaoyan/toefl/ielts/all)
    """
    news_service = get_news_service()
    news = await news_service.fetch_latest_news(category)
    return {
        "total": len(news),
        "news": news,
    }


@router.get("/refresh")
async def refresh_news():
    """刷新新闻（强制更新）"""
    news_service = get_news_service()
    # 清除缓存
    import os
    cache_file = "data/news_cache.json"
    if os.path.exists(cache_file):
        os.remove(cache_file)

    news = await news_service.fetch_latest_news()
    return {
        "message": "新闻已刷新",
        "total": len(news),
        "news": news,
    }


@router.get("/categories")
async def get_categories():
    """获取新闻分类"""
    return {
        "categories": [
            {"key": "kaoyan", "name": "考研", "icon": "📚"},
            {"key": "toefl", "name": "托福", "icon": "🌍"},
            {"key": "ielts", "name": "雅思", "icon": "✈️"},
        ]
    }
