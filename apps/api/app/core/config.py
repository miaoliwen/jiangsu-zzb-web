from pathlib import Path
from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# 解析 env 文件绝对路径，避免 CWD 不一致导致找不到
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    app_name: str = "登科阁 API"
    frontend_origin: str = "http://127.0.0.1:3000"
    jwt_secret: str = Field(
        default="denkoge-dev-secret-change-in-production",
        description="必须与 Next.js 的 DENKOGE_JWT_SECRET 一致；生产环境请使用高强度随机串并通过环境变量覆盖",
    )
    jwt_algorithm: str = "HS256"
    jwt_expire_days: int = 7
    cookie_secure: bool = False
    auth_transport_private_key: str | None = None
    exam_name: str = "2027 江苏专转本考试"
    exam_date: str = "2027-03-20"
    database_url: str | None = Field(
        default=None,
        validation_alias=AliasChoices("DENKOGE_DATABASE_URL", "DATABASE_URL"),
    )
    db_auto_init: bool = True
    db_seed_sample_data: bool = True
    ai_langchain_enabled: bool = True
    ai_api_key: str | None = None
    ai_base_url: str | None = None
    ai_model: str = "gpt-4.1-mini"
    ai_temperature: float = 0.3
    ai_request_timeout: int = 45
    ai_max_retries: int = 2

    model_config = SettingsConfigDict(
        env_prefix="DENKOGE_",
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
