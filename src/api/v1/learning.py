"""
学习进度接口
错题本、学习统计、复习提醒
"""
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.api.deps import get_current_user_optional
from src.core.security import TokenData
from src.models.learning import MistakeCreate, LearningStats, MasteryLevel

router = APIRouter(prefix="/learning", tags=["learning"])


class MistakeResponse(BaseModel):
    """错题响应"""
    id: int
    question_content: str
    user_answer: str
    correct_answer: str
    explanation: Optional[str]
    knowledge_point: Optional[str]
    created_at: datetime
    next_review: Optional[datetime]


class ProgressResponse(BaseModel):
    """进度响应"""
    date: str
    study_duration: int
    questions_answered: int
    correct_count: int
    correct_rate: float


class ReviewScheduleResponse(BaseModel):
    """复习计划响应"""
    items: List[dict]
    total: int


# 模拟数据存储
_mock_mistakes = []
_mock_progress = []
_mock_study_plan = None


# ============== 错题本 ==============

@router.get("/mistakes", response_model=List[MistakeResponse])
async def list_mistakes(
    knowledge_point: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取错题列表"""
    # 返回模拟数据
    mistakes = [
        {
            "id": 1,
            "question_content": "The teacher suggested that he _____ harder.",
            "user_answer": "studies",
            "correct_answer": "study",
            "explanation": "suggest后的从句使用虚拟语气，谓语用(should)+动词原形",
            "knowledge_point": "虚拟语气",
            "created_at": datetime.now(),
            "next_review": datetime.now() + timedelta(days=1),
        },
        {
            "id": 2,
            "question_content": "阅读理解第3题：作者的态度是什么？",
            "user_answer": "A. 支持的",
            "correct_answer": "C. 客观的",
            "explanation": "文章使用了客观的描述方式，没有明显的情感倾向",
            "knowledge_point": "阅读理解",
            "created_at": datetime.now() - timedelta(days=1),
            "next_review": datetime.now(),
        },
        {
            "id": 3,
            "question_content": "翻译：It is universally acknowledged that...",
            "user_answer": "它被普遍认为...",
            "correct_answer": "众所周知...",
            "explanation": "这是固定翻译表达，应译为'众所周知'",
            "knowledge_point": "翻译技巧",
            "created_at": datetime.now() - timedelta(days=2),
            "next_review": datetime.now() + timedelta(days=2),
        },
    ]

    if knowledge_point:
        mistakes = [m for m in mistakes if m.get("knowledge_point") == knowledge_point]

    return mistakes[skip:skip+limit]


@router.post("/mistakes", response_model=MistakeResponse)
async def add_mistake(
    mistake: MistakeCreate,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """添加错题"""
    new_mistake = {
        "id": len(_mock_mistakes) + 1,
        "question_content": mistake.question_content,
        "user_answer": mistake.user_answer,
        "correct_answer": mistake.correct_answer,
        "explanation": mistake.explanation,
        "knowledge_point": None,
        "created_at": datetime.now(),
        "next_review": datetime.now() + timedelta(days=1),
    }
    _mock_mistakes.append(new_mistake)
    return new_mistake


@router.delete("/mistakes/{mistake_id}")
async def delete_mistake(
    mistake_id: int,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """删除错题"""
    return {"message": "success"}


@router.post("/mistakes/{mistake_id}/review")
async def review_mistake(
    mistake_id: int,
    correct: bool,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """复习错题"""
    # SM-2 算法计算下次复习时间
    if correct:
        next_review = datetime.now() + timedelta(days=3)
    else:
        next_review = datetime.now() + timedelta(days=1)

    return {
        "mistake_id": mistake_id,
        "review_count": 1,
        "next_review": next_review.strftime("%Y-%m-%d"),
        "message": "复习记录已更新",
    }


# ============== 学习进度 ==============

@router.get("/progress", response_model=List[ProgressResponse])
async def get_progress(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取学习进度"""
    # 返回最近7天的模拟数据
    progress = []
    for i in range(7):
        date = datetime.now() - timedelta(days=6-i)
        progress.append({
            "date": date.strftime("%Y-%m-%d"),
            "study_duration": 60 + i * 10,
            "questions_answered": 20 + i * 5,
            "correct_count": 15 + i * 3,
            "correct_rate": round((15 + i * 3) / (20 + i * 5) * 100, 1),
        })
    return progress


@router.get("/stats", response_model=LearningStats)
async def get_learning_stats(
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取学习统计"""
    return LearningStats(
        total_questions=350,
        correct_rate=75.5,
        total_study_time=1260,
        total_mistakes=45,
        mastered_points=28,
        weak_points=["虚拟语气", "定语从句", "听力笔记"],
    )


@router.get("/review-schedule", response_model=ReviewScheduleResponse)
async def get_review_schedule(
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取复习计划"""
    schedule = [
        {
            "mistake_id": 1,
            "question": "虚拟语气相关题目",
            "next_review": datetime.now().strftime("%Y-%m-%d"),
            "priority": 8,
        },
        {
            "mistake_id": 2,
            "question": "阅读理解态度题",
            "next_review": datetime.now().strftime("%Y-%m-%d"),
            "priority": 7,
        },
        {
            "mistake_id": 3,
            "question": "翻译固定表达",
            "next_review": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
            "priority": 5,
        },
    ]

    return ReviewScheduleResponse(
        items=schedule,
        total=len(schedule),
    )


# ============== 知识点进度 ==============

@router.get("/knowledge-points")
async def list_knowledge_points(
    category: Optional[str] = None,
    mastery: Optional[MasteryLevel] = None,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取知识点列表"""
    points = [
        {"id": 1, "name": "虚拟语气", "category": "语法", "mastery": "familiar", "practice_count": 15, "correct_rate": 60},
        {"id": 2, "name": "定语从句", "category": "语法", "mastery": "unknown", "practice_count": 8, "correct_rate": 45},
        {"id": 3, "name": "阅读理解", "category": "技巧", "mastery": "mastered", "practice_count": 50, "correct_rate": 85},
        {"id": 4, "name": "听力笔记", "category": "技巧", "mastery": "familiar", "practice_count": 20, "correct_rate": 70},
        {"id": 5, "name": "翻译技巧", "category": "技巧", "mastery": "familiar", "practice_count": 12, "correct_rate": 65},
    ]

    if category:
        points = [p for p in points if p["category"] == category]
    if mastery:
        points = [p for p in points if p["mastery"] == mastery.value]

    return {
        "total": len(points),
        "items": points,
    }


@router.get("/knowledge-points/{point_id}")
async def get_knowledge_point_progress(
    point_id: int,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取知识点进度"""
    return {
        "id": point_id,
        "name": "虚拟语气",
        "mastery_level": "familiar",
        "practice_count": 15,
        "correct_count": 9,
        "correct_rate": 60.0,
        "recent_mistakes": [
            "suggest后的从句使用虚拟语气",
            "wish后接虚拟语气的时态选择",
        ],
        "related_points": ["倒装句", "条件句"],
    }


@router.post("/knowledge-points/{point_id}/practice")
async def record_practice(
    point_id: int,
    correct: bool,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """记录知识点练习"""
    return {
        "point_id": point_id,
        "mastery_level": "familiar" if correct else "unknown",
        "message": "练习记录已更新",
    }


# ============== 学习计划 ==============

@router.get("/plan")
async def get_study_plan(
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取学习计划"""
    return {
        "title": "考研英语冲刺计划",
        "duration_days": 90,
        "current_day": 45,
        "daily_tasks": [
            {"day": 45, "tasks": ["阅读理解练习", "词汇复习", "错题回顾"], "duration_minutes": 120},
        ],
        "milestones": [
            {"day": 30, "goal": "完成基础词汇", "status": "completed"},
            {"day": 60, "goal": "完成真题训练", "status": "in_progress"},
            {"day": 90, "goal": "考前冲刺", "status": "pending"},
        ],
        "focus_areas": ["阅读理解", "写作", "翻译"],
    }


@router.post("/plan")
async def create_study_plan(
    goal: str,
    exam_type: str,
    exam_date: str,
    daily_hours: float = 2.0,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """创建学习计划"""
    return {
        "title": f"{exam_type}备考计划",
        "duration_days": 90,
        "daily_tasks": [
            {"day": 1, "tasks": ["词汇积累", "语法复习"], "duration_minutes": int(daily_hours * 60)},
        ],
        "milestones": [
            {"day": 30, "goal": "基础阶段完成"},
            {"day": 60, "goal": "强化阶段完成"},
            {"day": 90, "goal": "冲刺阶段完成"},
        ],
        "focus_areas": ["阅读", "听力", "写作", "口语"],
    }


@router.get("/plan/today")
async def get_today_tasks(
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """获取今日任务"""
    return {
        "tasks": [
            {"id": 1, "title": "完成阅读理解练习", "desc": "考研英语阅读Text1", "done": False, "points": 10},
            {"id": 2, "title": "复习虚拟语气", "desc": "语法知识点", "done": True, "points": 5},
            {"id": 3, "title": "背诵单词", "desc": "今日目标: 50词", "done": False, "points": 8},
        ],
        "completed": 1,
        "total": 3,
        "total_points": 23,
    }


@router.post("/plan/task/{task_id}/complete")
async def complete_task(
    task_id: int,
    user: Optional[TokenData] = Depends(get_current_user_optional),
):
    """完成任务"""
    return {
        "task_id": task_id,
        "completed": True,
        "points_earned": 10,
        "message": "任务完成！",
    }
