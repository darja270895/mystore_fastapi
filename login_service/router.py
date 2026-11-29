from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from login_service.database import get_db
from login_service.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserPublic,
    VerifyRequest,
    VerifyResponse,
)
from login_service.service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])
bearer_scheme = HTTPBearer(auto_error=True)


def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db_session=db)


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(
    body: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
):
    return await service.register(body)


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    service: AuthService = Depends(get_auth_service),
):
    return await service.login(body)


@router.get("/me", response_model=UserPublic)
async def me(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    service: AuthService = Depends(get_auth_service),
):
    return await service.me(credentials.credentials)


@router.post("/verify", response_model=VerifyResponse)
async def verify(
    body: VerifyRequest,
    service: AuthService = Depends(get_auth_service),
):
    """Other microservices call this to validate a JWT without sharing the DB."""
    return await service.verify(body.token)
