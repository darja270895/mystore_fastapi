from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from login_service.models import AuthUser


class AuthUserDBInterface:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_email(self, email: str) -> Optional[AuthUser]:
        result = await self.session.execute(
            select(AuthUser).where(AuthUser.email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: int) -> Optional[AuthUser]:
        result = await self.session.execute(
            select(AuthUser).where(AuthUser.id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_user(
        self,
        *,
        name: str,
        email: str,
        password_hash: str,
    ) -> AuthUser:
        user = AuthUser(name=name, email=email, password_hash=password_hash)
        self.session.add(user)
        await self.session.flush()
        return user
