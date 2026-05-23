"""应用配置"""

import os
import sys
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = ""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.database_url:
            if getattr(sys, 'frozen', False):
                db_path = os.path.join(os.path.dirname(sys.executable), "data.db")
            else:
                db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data.db")
            self.database_url = f"sqlite+aiosqlite:///{db_path}"

    # JWT
    secret_key: str = "caizhi-fengkong-jwt-secret-2026"
    access_token_expire_minutes: int = 1440  # 桌面版：24小时
    refresh_token_expire_days: int = 30
    algorithm: str = "HS256"

    # 应用
    app_name: str = "财智风控"
    debug: bool = False
    port: int = 8520

    model_config = {}


settings = Settings()
