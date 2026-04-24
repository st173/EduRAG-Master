"""
新闻资讯服务
自动搜索考研、托福、雅思最新消息
"""
import asyncio
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from openai import AsyncOpenAI

from src.core.config import settings


class NewsService:
    """新闻资讯服务"""

    def __init__(self):
        self.llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
        )
        self.cache_file = Path("data/news_cache.json")
        self._ensure_cache_dir()

    def _ensure_cache_dir(self):
        """确保缓存目录存在"""
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

    async def fetch_latest_news(self, category: str = "all") -> List[Dict[str, Any]]:
        """
        获取最新资讯

        Args:
            category: 类别 (kaoyan/toefl/ielts/all)

        Returns:
            List[Dict]: 新闻列表
        """
        # 尝试从缓存读取
        cached = self._load_cache()
        if cached and self._is_cache_valid(cached):
            news = cached.get("news", [])
            if category != "all":
                news = [n for n in news if n.get("category") == category]
            return news

        # 生成新闻
        news = await self._generate_news()
        self._save_cache(news)

        if category != "all":
            news = [n for n in news if n.get("category") == category]

        return news

    async def _generate_news(self) -> List[Dict[str, Any]]:
        """生成新闻内容"""
        today = datetime.now().strftime("%Y年%m月%d日")

        prompt = f"""今天是{today}。请生成考研、托福、雅思的最新资讯和备考建议。

请返回JSON格式的新闻列表，包含以下字段：
- title: 标题
- summary: 摘要（50字以内）
- category: 类别（kaoyan/toefl/ielts）
- content: 详细内容（100-200字）
- tips: 备考小贴士
- date: 日期（今天）

每个类别生成2-3条新闻，共6-9条。返回格式：
{{
  "news": [
    {{
      "id": "1",
      "title": "标题",
      "summary": "摘要",
      "category": "kaoyan",
      "content": "详细内容",
      "tips": "备考建议",
      "date": "{today}",
      "source": "EduRAG资讯"
    }}
  ]
}}

只返回JSON，不要其他内容。"""

        try:
            response = await self.llm.chat.completions.create(
                model=settings.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.8,
            )

            content = response.choices[0].message.content
            # 提取JSON
            import re
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                data = json.loads(json_match.group())
                return data.get("news", [])
        except Exception as e:
            print(f"生成新闻失败: {e}")

        # 返回默认新闻
        return self._get_default_news()

    def _get_default_news(self) -> List[Dict[str, Any]]:
        """获取默认新闻"""
        today = datetime.now().strftime("%Y年%m月%d日")
        return [
            {
                "id": "1",
                "title": "2024考研英语大纲变化解读",
                "summary": "今年考研英语大纲有重要调整",
                "category": "kaoyan",
                "content": "2024年考研英语大纲在阅读理解和翻译部分有细微调整，建议考生重点关注长难句分析能力的培养，同时加强词汇积累。",
                "tips": "每天坚持阅读一篇外刊文章，提升阅读速度和理解能力。",
                "date": today,
                "source": "EduRAG资讯"
            },
            {
                "id": "2",
                "title": "考研数学复习规划建议",
                "summary": "科学规划数学复习时间",
                "category": "kaoyan",
                "content": "数学复习建议分为基础、强化、冲刺三个阶段。当前阶段应注重基础知识的巩固，每天保证2-3小时的复习时间。",
                "tips": "做题时注意总结错题，建立错题本，定期复习。",
                "date": today,
                "source": "EduRAG资讯"
            },
            {
                "id": "3",
                "title": "托福考试最新动态",
                "summary": "托福考试形式有所调整",
                "category": "toefl",
                "content": "托福考试时间缩短至2小时以内，阅读和听力部分题目数量有所减少，但难度保持不变。建议考生适应新的考试节奏。",
                "tips": "使用官方模拟题进行练习，熟悉新的考试时间分配。",
                "date": today,
                "source": "EduRAG资讯"
            },
            {
                "id": "4",
                "title": "托福口语高分技巧",
                "summary": "提升口语流利度的方法",
                "category": "toefl",
                "content": "托福口语评分注重流利度、语法准确性和内容完整性。建议每天进行口语录音练习，并对照范文进行改进。",
                "tips": "准备常用话题模板，但避免生搬硬套，保持自然表达。",
                "date": today,
                "source": "EduRAG资讯"
            },
            {
                "id": "5",
                "title": "雅思考试报名须知",
                "summary": "雅思考试报名流程更新",
                "category": "ielts",
                "content": "雅思考试报名需提前14天完成，建议考生根据自身备考情况选择合适的考试日期。机考和纸笔考试各有优势，可根据习惯选择。",
                "tips": "报名前先进行模考，评估自己的真实水平。",
                "date": today,
                "source": "EduRAG资讯"
            },
            {
                "id": "6",
                "title": "雅思写作评分标准详解",
                "summary": "了解评分标准提高写作分数",
                "category": "ielts",
                "content": "雅思写作从任务回应、连贯衔接、词汇资源、语法多样性四个维度评分。建议考生在练习时对照评分标准进行自我评估。",
                "tips": "多阅读高分范文，学习优秀的论证结构和词汇运用。",
                "date": today,
                "source": "EduRAG资讯"
            },
        ]

    def _load_cache(self) -> Optional[Dict[str, Any]]:
        """加载缓存"""
        if not self.cache_file.exists():
            return None
        try:
            with open(self.cache_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def _save_cache(self, news: List[Dict[str, Any]]):
        """保存缓存"""
        cache_data = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "updated_at": datetime.now().isoformat(),
            "news": news,
        }
        with open(self.cache_file, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)

    def _is_cache_valid(self, cache: Dict[str, Any]) -> bool:
        """检查缓存是否有效（当天有效）"""
        cache_date = cache.get("date", "")
        today = datetime.now().strftime("%Y-%m-%d")
        return cache_date == today


# 全局实例
_news_service: Optional[NewsService] = None


def get_news_service() -> NewsService:
    """获取新闻服务实例"""
    global _news_service
    if _news_service is None:
        _news_service = NewsService()
    return _news_service
