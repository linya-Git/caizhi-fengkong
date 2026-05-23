"""AI 对话路由（SSE 流式 + 历史记录）"""

from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chat import ChatRequest
from app.services.ai_service import AIService
from app.dependencies import get_current_user_id
from app.repositories.chat_repo import ChatRepository

router = APIRouter(prefix="/api/chat", tags=["AI对话"])


@router.post("")
async def chat(
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    user_id: int | None = Depends(get_current_user_id),
):
    """AI 对话（非流式）"""
    response = await AIService.chat(body.message)

    # 登录用户保存对话记录
    if user_id:
        repo = ChatRepository(db)
        await repo.save(user_id, "user", body.message)
        await repo.save(user_id, "ai", response)

    return {"response": response}


@router.post("/stream")
async def chat_stream(
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    user_id: int | None = Depends(get_current_user_id),
):
    """AI 对话（SSE 流式输出）"""
    # 登录用户先保存用户消息
    if user_id:
        repo = ChatRepository(db)
        await repo.save(user_id, "user", body.message)

    full_response = ""

    async def event_generator():
        nonlocal full_response
        try:
            async for token in AIService.chat_stream(body.message):
                full_response += token
                yield {"data": token}
        finally:
            # 流式结束后保存 AI 回复
            if user_id and full_response:
                await repo.save(user_id, "ai", full_response)

    return EventSourceResponse(
        event_generator(),
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/history")
async def history(
    db: AsyncSession = Depends(get_db),
    user_id: int | None = Depends(get_current_user_id),
):
    """获取当前用户的对话历史"""
    if not user_id:
        return {"messages": []}

    records = await ChatRepository(db).get_by_user_id(user_id, limit=50)
    # 倒序取出后翻转，使对话按时间正序
    records.reverse()
    return {
        "messages": [
            {
                "role": r.role,
                "content": r.content,
                "created_at": r.created_at.isoformat() if r.created_at else "",
            }
            for r in records
        ]
    }
