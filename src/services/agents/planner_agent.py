"""
Planner Agent
学习规划、进度追踪、弱项诊断
"""
import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from openai import AsyncOpenAI

from src.core.config import settings


@dataclass
class StudyPlan:
    """学习计划"""
    title: str
    duration_days: int
    daily_tasks: List[Dict[str, Any]]
    milestones: List[Dict[str, Any]]
    focus_areas: List[str]


@dataclass
class ProgressReport:
    """进度报告"""
    total_study_time: int  # 分钟
    questions_answered: int
    correct_rate: float
    weak_points: List[str]
    strong_points: List[str]
    recommendations: List[str]


class PlannerAgent:
    """Planner Agent - 学习规划与进度追踪"""

    def __init__(self):
        self.llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=60.0,
            max_retries=2,
        )
        self.model = settings.model_name

    async def _call_llm_with_retry(self, messages: List[Dict[str, str]], max_tokens: int = 1000, temperature: float = 0.7):
        """带重试的 LLM 调用"""
        last_error = None
        for attempt in range(3):
            try:
                return await self.llm.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
            except Exception as e:
                last_error = e
                error_msg = str(e)
                if "502" in error_msg or "server_error" in error_msg:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise
        raise last_error

    async def create_plan(
        self,
        goal: str,
        exam_type: str,
        exam_date: str,
        current_level: str = "medium",
        daily_hours: float = 2.0,
    ) -> StudyPlan:
        """
        创建学习计划

        Args:
            goal: 目标（如"考研英语80分"）
            exam_type: 考试类型
            exam_date: 考试日期
            current_level: 当前水平
            daily_hours: 每日学习时长

        Returns:
            StudyPlan: 学习计划
        """
        # 计算剩余天数
        try:
            exam_dt = datetime.strptime(exam_date, "%Y-%m-%d")
            days_left = (exam_dt - datetime.now()).days
        except Exception:
            days_left = 90

        prompt = f"""请为以下情况制定学习计划：

目标: {goal}
考试类型: {exam_type}
考试日期: {exam_date}
剩余天数: {days_left}
当前水平: {current_level}
每日学习时长: {daily_hours}小时

请返回 JSON 格式的学习计划:
{{
    "title": "计划标题",
    "duration_days": {days_left},
    "daily_tasks": [
        {{"day": 1, "tasks": ["任务1", "任务2"], "duration_minutes": 120}},
        ...
    ],
    "milestones": [
        {{"day": 30, "goal": "里程碑目标", "checklist": ["检查项1", "检查项2"]}},
        ...
    ],
    "focus_areas": ["重点领域1", "重点领域2"]
}}

只返回 JSON，不要解释。"""

        response = await self._call_llm_with_retry(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
        )

        return self._parse_plan_response(response.choices[0].message.content)

    def _parse_plan_response(self, response: str) -> StudyPlan:
        """解析计划响应"""
        import json
        import re

        json_match = re.search(r'\{[\s\S]*\}', response)
        if not json_match:
            return StudyPlan(
                title="默认学习计划",
                duration_days=90,
                daily_tasks=[],
                milestones=[],
                focus_areas=[],
            )

        try:
            data = json.loads(json_match.group())
            return StudyPlan(
                title=data.get("title", "学习计划"),
                duration_days=data.get("duration_days", 90),
                daily_tasks=data.get("daily_tasks", []),
                milestones=data.get("milestones", []),
                focus_areas=data.get("focus_areas", []),
            )
        except Exception:
            return StudyPlan(
                title="学习计划",
                duration_days=90,
                daily_tasks=[],
                milestones=[],
                focus_areas=[],
            )

    async def analyze_progress(
        self,
        learning_records: List[Dict[str, Any]],
        mistakes: List[Dict[str, Any]],
        knowledge_progress: List[Dict[str, Any]],
    ) -> ProgressReport:
        """
        分析学习进度

        Args:
            learning_records: 学习记录
            mistakes: 错题记录
            knowledge_progress: 知识点进度

        Returns:
            ProgressReport: 进度报告
        """
        # 计算统计数据
        total_time = sum(r.get("study_duration", 0) for r in learning_records)
        total_questions = sum(r.get("questions_answered", 0) for r in learning_records)
        total_correct = sum(r.get("correct_count", 0) for r in learning_records)

        correct_rate = total_correct / total_questions if total_questions > 0 else 0

        # 分析弱项
        weak_points = self._analyze_weak_points(mistakes, knowledge_progress)
        strong_points = self._analyze_strong_points(knowledge_progress)

        # 生成建议
        recommendations = await self._generate_recommendations(
            correct_rate,
            weak_points,
            strong_points,
        )

        return ProgressReport(
            total_study_time=total_time,
            questions_answered=total_questions,
            correct_rate=correct_rate,
            weak_points=weak_points,
            strong_points=strong_points,
            recommendations=recommendations,
        )

    def _analyze_weak_points(
        self,
        mistakes: List[Dict[str, Any]],
        knowledge_progress: List[Dict[str, Any]],
    ) -> List[str]:
        """分析弱项"""
        # 统计错题知识点
        point_counts = {}
        for mistake in mistakes:
            point = mistake.get("knowledge_point")
            if point:
                point_counts[point] = point_counts.get(point, 0) + 1

        # 排序
        sorted_points = sorted(
            point_counts.items(),
            key=lambda x: x[1],
            reverse=True,
        )

        return [p[0] for p in sorted_points[:5]]

    def _analyze_strong_points(
        self,
        knowledge_progress: List[Dict[str, Any]],
    ) -> List[str]:
        """分析强项"""
        strong = []
        for kp in knowledge_progress:
            if kp.get("mastery_level") == "mastered":
                strong.append(kp.get("knowledge_point", ""))

        return strong[:5]

    async def _generate_recommendations(
        self,
        correct_rate: float,
        weak_points: List[str],
        strong_points: List[str],
    ) -> List[str]:
        """生成建议"""
        prompt = f"""基于以下学习数据，给出 3-5 条具体可执行的学习建议：

正确率: {correct_rate:.1%}
弱项: {', '.join(weak_points) if weak_points else '无明显弱项'}
强项: {', '.join(strong_points) if strong_points else '无明显强项'}

请直接列出建议，每行一条，要具体可操作。"""

        response = await self._call_llm_with_retry(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )

        recommendations = []
        for line in response.choices[0].message.content.split("\n"):
            line = line.strip()
            if line:
                if line[0].isdigit() and "." in line:
                    line = line.split(".", 1)[-1].strip()
                recommendations.append(line)

        return recommendations[:5]

    async def generate_study_plan(
        self,
        query: str,
        exam_type: str = "雅思",
        target_score: str = "7.0",
    ) -> str:
        """
        根据用户查询生成学习计划

        Args:
            query: 用户查询
            exam_type: 考试类型
            target_score: 目标分数

        Returns:
            str: 学习计划文本
        """
        prompt = f"""你是{exam_type}备考专家。用户请求：{query}

请制定一份{exam_type}备考计划（目标{target_score}分以上），包含：

1. 备考策略（2-3句话）
2. 各科目训练要点（听力、阅读、写作、口语各1-2点）
3. 每日学习安排建议
4. 推荐资源

用简洁清晰的格式输出。"""

        response = await self._call_llm_with_retry(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
        )

        return response.choices[0].message.content

    async def get_today_tasks(
        self,
        plan: StudyPlan,
        current_day: int,
    ) -> List[Dict[str, Any]]:
        """获取今日任务"""
        for task in plan.daily_tasks:
            if task.get("day") == current_day:
                return task.get("tasks", [])

        # 如果没有预设任务，生成推荐任务
        return await self._generate_daily_tasks(plan.focus_areas)

    async def _generate_daily_tasks(
        self,
        focus_areas: List[str],
    ) -> List[Dict[str, Any]]:
        """生成每日任务"""
        tasks = []

        for i, area in enumerate(focus_areas[:3]):
            tasks.append({
                "type": "practice",
                "content": f"练习{area}相关题目",
                "duration_minutes": 30,
                "priority": i + 1,
            })

        return tasks

    def calculate_review_schedule(
        self,
        mistakes: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        计算复习计划（基于 SM-2 算法）

        Args:
            mistakes: 错题列表

        Returns:
            List[Dict]: 复习计划
        """
        schedule = []
        today = datetime.now()

        for mistake in mistakes:
            # 获取 SM-2 参数
            ef = mistake.get("easiness_factor", 2.5)
            interval = mistake.get("interval", 1)
            review_count = mistake.get("review_count", 0)

            # 计算下次复习日期
            if review_count == 0:
                next_review = today + timedelta(days=1)
            elif review_count == 1:
                next_review = today + timedelta(days=6)
            else:
                next_review = today + timedelta(days=int(interval * ef))

            schedule.append({
                "mistake_id": mistake.get("id"),
                "next_review": next_review.strftime("%Y-%m-%d"),
                "priority": self._calculate_priority(mistake),
            })

        # 按优先级排序
        schedule.sort(key=lambda x: x["priority"], reverse=True)

        return schedule

    def _calculate_priority(self, mistake: Dict[str, Any]) -> int:
        """计算复习优先级"""
        # 基于错误次数、难度等因素
        review_count = mistake.get("review_count", 0)
        priority = 10 - review_count  # 复习次数越少，优先级越高
        return max(1, priority)
