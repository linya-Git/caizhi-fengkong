"""认证依赖：从 JWT 解析当前用户"""

from fastapi import Header, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.auth_service import AuthService
from app.repositories.user_repo import UserRepository


async def get_current_user_id(authorization: str = Header(None)) -> int | None:
    """从 Bearer token 解析用户 ID，未登录返回 None"""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        payload = AuthService.decode_token(authorization[7:])
        return int(payload["sub"])
    except Exception:
        return None
