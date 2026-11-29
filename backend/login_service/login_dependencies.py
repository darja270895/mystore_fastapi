"""
Composition root of the login service (same role as backend/dependencies.py).

The only place that knows which adapter implements which port.
"""

from functools import lru_cache

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.login_service.login_adapters import JwtTokenIssuer, ScryptPasswordHasher
from backend.login_service.login_config import login_settings
from backend.login_service.login_database import get_login_db
from backend.login_service.login_db_interface import LoginDbInterface
from backend.login_service.login_ports import AccountRepository, PasswordHasher, TokenIssuer
from backend.login_service.login_service import LoginService


@lru_cache
def get_password_hasher() -> PasswordHasher:
    """Stateless, so one instance per process."""
    return ScryptPasswordHasher()


@lru_cache
def get_token_issuer() -> TokenIssuer:
    return JwtTokenIssuer(
        secret=login_settings.LOGIN_JWT_SECRET,
        algorithm=login_settings.LOGIN_JWT_ALGORITHM,
        issuer=login_settings.LOGIN_JWT_ISSUER,
        ttl_seconds=login_settings.LOGIN_ACCESS_TOKEN_TTL_SECONDS,
    )


def get_account_repository(db: AsyncSession = Depends(get_login_db)) -> AccountRepository:
    return LoginDbInterface(db)


def get_login_service(
    accounts: AccountRepository = Depends(get_account_repository),
    hasher: PasswordHasher = Depends(get_password_hasher),
    tokens: TokenIssuer = Depends(get_token_issuer),
) -> LoginService:
    return LoginService(accounts=accounts, hasher=hasher, tokens=tokens)
