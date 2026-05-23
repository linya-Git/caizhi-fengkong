"""全局异常处理中间件（无外部依赖）"""

import traceback

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class ExceptionHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except Exception as exc:
            print(f"[错误] {request.url.path}: {exc}")
            traceback.print_exc()
            return JSONResponse(
                status_code=500,
                content={"detail": "服务器内部错误"},
            )
