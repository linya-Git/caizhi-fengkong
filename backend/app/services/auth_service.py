"""认证服务"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status

from app.config import settings
from app.repositories.user_repo import UserRepository

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)

    async def register(self, username: str, password: str):
        if await self.repo.username_exists(username):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="用户名已存在")
        hashed = self.hash_password(password)
        return await self.repo.create(username, hashed)

    async def login(self, username: str, password: str) -> dict:
        user = await self.repo.get_by_username(username)
        if not user or not self.verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
        access_token = self._create_token(str(user.id), user.username, "access")
        refresh_token = self._create_token(str(user.id), user.username, "refresh")
        return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

    def refresh_access_token(self, refresh_token: str) -> dict:
        try:
            payload = jwt.decode(refresh_token, settings.secret_key, algorithms=[settings.algorithm])
            if payload.get("type") != "refresh":
                raise HTTPException(status_code=401, detail="无效的刷新令牌")
            new_access = self._create_token(payload["sub"], payload["username"], "access")
            return {"access_token": new_access, "token_type": "bearer"}
        except JWTError:
            raise HTTPException(status_code=401, detail="刷新令牌已过期")

    def _create_token(self, user_id: str, username: str, token_type: str) -> str:
        minutes = settings.access_token_expire_minutes if token_type == "access" else settings.refresh_token_expire_days * 1440
        expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
        return jwt.encode(
            {"sub": user_id, "username": username, "exp": expire, "type": token_type},
            settings.secret_key,
            algorithm=settings.algorithm,
        )

    @staticmethod
    def decode_token(token: str) -> dict:
        try:
            payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
            if payload.get("type") != "access":
                raise HTTPException(status_code=401, detail="无效的访问令牌")
            return payload
        except JWTError:
            raise HTTPException(status_code=401, detail="令牌已过期")
