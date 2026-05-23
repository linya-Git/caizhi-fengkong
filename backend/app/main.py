"""财智风控 FastAPI 桌面入口"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database import engine, Base
from app.routers import auth, assess, report, chat
from app.middleware import ExceptionHandlerMiddleware

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "frontend", "dist")


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[财智风控] 启动中...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(f"[财智风控] 数据库就绪")
    yield
    await engine.dispose()
    print(f"[财智风控] 已关闭")


app = FastAPI(title=settings.app_name, version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(ExceptionHandlerMiddleware)

app.include_router(auth.router)
app.include_router(assess.router)
app.include_router(report.router)
app.include_router(chat.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}


# 前端静态文件（Vue 构建产物）
if os.path.exists(FRONTEND_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
else:
    @app.get("/")
    async def no_frontend():
        return {"message": "前端未构建，请先运行 npm run build"}
