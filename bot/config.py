"""Bot configuration using pydantic-settings."""
import os
from pydantic_settings import BaseSettings


class BotSettings(BaseSettings):
    # Telegram
    telegram_bot_token: str = ""
    telegram_bot_username: str = ""

    # Backend API
    api_base_url: str = "http://backend:8000/api/v1"

    # Redis
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 1  # use db 1 for bot (db 0 is backend)

    # Mini App URL
    mini_app_url: str = ""

    # Admin chat IDs
    telegram_admin_chat_ids: str = ""

    class Config:
        env_file = "/app/../.env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def redis_url(self) -> str:
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def admin_chat_ids(self) -> list[int]:
        if not self.telegram_admin_chat_ids:
            return []
        return [int(x.strip()) for x in self.telegram_admin_chat_ids.split(",") if x.strip()]


settings = BotSettings()
