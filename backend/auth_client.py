"""
HTTP client for the login microservice.

Reuse one AsyncClient (connection pool) via FastAPI lifespan / app.state.
"""

from __future__ import annotations

from typing import Any

import httpx

from backend.config import settings


class LoginServiceClient:
    def __init__(self, client: httpx.AsyncClient):
        self._client = client

    async def verify_token(self, token: str) -> dict[str, Any]:
        response = await self._client.post(
            "/auth/verify",
            json={"token": token},
        )
        response.raise_for_status()
        return response.json()

    async def get_me(self, token: str) -> dict[str, Any]:
        response = await self._client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        return response.json()


def build_login_http_client() -> httpx.AsyncClient:
    """Shared pooled client — attach to app.state in lifespan, close on shutdown."""
    return httpx.AsyncClient(
        base_url=settings.LOGIN_SERVICE_URL,
        timeout=3.0,
    )
