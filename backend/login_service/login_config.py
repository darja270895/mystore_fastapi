"""
Runtime configuration of the login microservice.

Deliberately NOT shared with `backend.config`: the service is deployed and scaled on its own,
so it owns its settings, its `.env` file and its database. Every variable is prefixed with
`LOGIN_` so it can never collide with the main application's variables.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parent / ".env"

# Only usable for local development. Kubernetes injects the real value from a Secret.
INSECURE_DEV_JWT_SECRET = "dev-only-insecure-secret-change-me-before-deploying"


class LoginSettings(BaseSettings):
    LOGIN_DATABASE_URL: str = "sqlite+aiosqlite:///./login.db"
    LOGIN_SQL_ECHO: bool = False
    # Create missing tables on startup (the service has no Alembic history of its own yet).
    LOGIN_AUTO_CREATE_TABLES: bool = True

    LOGIN_JWT_SECRET: str = INSECURE_DEV_JWT_SECRET
    LOGIN_JWT_ALGORITHM: str = "HS256"
    LOGIN_JWT_ISSUER: str = "mystore-login"
    LOGIN_ACCESS_TOKEN_TTL_SECONDS: int = 3600

    # Process settings used by `python -m backend.login_service.login_main`
    LOGIN_HOST: str = "0.0.0.0"
    LOGIN_PORT: int = 8001
    LOGIN_WORKERS: int = 1
    LOGIN_RELOAD: bool = False

    # Kubernetes Downward API (the Deployment injects the real pod name)
    POD_NAME: str = "local-login-pod"

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


login_settings = LoginSettings()
