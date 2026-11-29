from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    SQLALCHEMY_DATABASE_URL: str = "sqlite+aiosqlite:///./login_service.db"
    SQL_ECHO: bool = False

    UVICORN_HOST: str = "0.0.0.0"
    UVICORN_PORT: int = 8001
    UVICORN_RELOAD: bool = False

    # HS256 secret — override in real deployments
    JWT_SECRET: str = "dev-login-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
