"""
用户管理接口
"""
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr

from src.api.deps import get_current_user
from src.core.security import create_access_token, TokenData
from src.models.user import UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


class LoginRequest(BaseModel):
    """登录请求"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """登录响应"""
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class RegisterResponse(BaseModel):
    """注册响应"""
    id: int
    username: str
    email: str


@router.post("/register", response_model=RegisterResponse)
async def register(user_data: UserCreate):
    """用户注册"""
    # TODO: 实现注册逻辑
    # 1. 检查用户名/邮箱是否已存在
    # 2. 密码加密
    # 3. 创建用户

    return RegisterResponse(
        id=1,
        username=user_data.username,
        email=user_data.email,
    )


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """用户登录"""
    # TODO: 实现登录逻辑
    # 1. 验证用户名密码
    # 2. 生成 token

    # 模拟登录成功
    access_token = create_access_token(
        user_id=1,
        username=request.username,
        is_vip=False,
    )

    return LoginResponse(
        access_token=access_token,
        user=UserRead(
            id=1,
            username=request.username,
            email="user@example.com",
            is_active=True,
            is_vip=False,
            created_at="2024-01-01T00:00:00",
            updated_at="2024-01-01T00:00:00",
        ),
    )


@router.get("/me", response_model=UserRead)
async def get_current_user_info(
    user: TokenData = Depends(get_current_user),
):
    """获取当前用户信息"""
    # TODO: 从数据库获取完整用户信息
    return UserRead(
        id=user.user_id,
        username=user.username or "",
        email="user@example.com",
        is_active=True,
        is_vip=user.is_vip,
        created_at="2024-01-01T00:00:00",
        updated_at="2024-01-01T00:00:00",
    )


@router.put("/me", response_model=UserRead)
async def update_current_user(
    user_data: UserUpdate,
    user: TokenData = Depends(get_current_user),
):
    """更新当前用户信息"""
    # TODO: 更新数据库
    return UserRead(
        id=user.user_id,
        username=user.username or "",
        email="user@example.com",
        nickname=user_data.nickname,
        avatar=user_data.avatar,
        is_active=True,
        is_vip=user.is_vip,
        created_at="2024-01-01T00:00:00",
        updated_at="2024-01-01T00:00:00",
    )


@router.post("/me/vip")
async def upgrade_to_vip(
    user: TokenData = Depends(get_current_user),
):
    """升级为 VIP"""
    # TODO: 处理 VIP 升级逻辑
    return {
        "message": "VIP 升级成功",
        "expire_at": "2025-01-01",
    }


@router.get("/me/stats")
async def get_user_stats(
    user: TokenData = Depends(get_current_user),
):
    """获取用户统计"""
    return {
        "total_questions": 0,
        "correct_rate": 0.0,
        "total_study_time": 0,
        "total_mistakes": 0,
        "streak_days": 0,
    }
