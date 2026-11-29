from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from login_service.config import settings
from login_service.db_interface import AuthUserDBInterface
from login_service.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserPublic,
    VerifyResponse,
)
from login_service.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


class AuthService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.db = AuthUserDBInterface(db_session)

    async def register(self, data: RegisterRequest) -> UserPublic:
        existing = await self.db.get_by_email(data.email.lower())
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exists",
            )

        user = await self.db.create_user(
            name=data.name.strip(),
            email=data.email.lower(),
            password_hash=hash_password(data.password),
        )
        await self.db_session.commit()
        await self.db_session.refresh(user)
        return UserPublic.model_validate(user)

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self.db.get_by_email(data.email.lower())
        if user is None or not verify_password(data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        token = create_access_token(
            subject=str(user.id),
            extra={"email": user.email, "name": user.name},
        )
        return TokenResponse(
            access_token=token,
            expires_in=settings.JWT_EXPIRE_MINUTES * 60,
        )

    async def me(self, token: str) -> UserPublic:
        payload = self._decode_or_401(token)
        user_id = int(payload["sub"])
        user = await self.db.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )
        return UserPublic.model_validate(user)

    async def verify(self, token: str) -> VerifyResponse:
        try:
            payload = decode_access_token(token)
            user_id = int(payload["sub"])
        except (ValueError, KeyError, TypeError) as exc:
            return VerifyResponse(valid=False, detail=str(exc))

        user = await self.db.get_by_id(user_id)
        if user is None:
            return VerifyResponse(valid=False, detail="User not found")

        return VerifyResponse(
            valid=True,
            user_id=user.id,
            email=user.email,
            name=user.name,
        )

    @staticmethod
    def _decode_or_401(token: str) -> dict:
        try:
            return decode_access_token(token)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(exc),
            ) from exc
