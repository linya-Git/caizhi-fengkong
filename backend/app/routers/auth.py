"""认证路由：注册、登录、刷新令牌"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshRequest
from app.repositories.user_repo import UserRepository
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["认证"])


def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))


@router.post("/register", status_code=201)
async def register(
    body: RegisterRequest, auth: AuthService = Depends(get_auth_service)
):
    await auth.register(body.username, body.password)
    return {"message": "注册成功", "redirect": "/login"}


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest, auth: AuthService = Depends(get_auth_service)
):
    return await auth.login(body.username, body.password)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    body: RefreshRequest, auth: AuthService = Depends(get_auth_service)
):
    result = auth.refresh_access_token(body.refresh_token)
    return {**result, "refresh_token": body.refresh_token}
