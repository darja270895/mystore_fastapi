"""
Login microservice entrypoint.

Run from repo root (separate process / port from mystore backend):
  python -m login_service.main

Default: http://127.0.0.1:8001
  POST /auth/register
  POST /auth/login
  GET  /auth/me
  POST /auth/verify
"""

from contextlib import asynccontextmanager
import logging
import sys

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncEngine

from login_service.config import settings
from login_service.database import engine
from login_service.models import Base
from login_service.router import router as auth_router

logger = logging.getLogger(__name__)


async def _create_tables(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await _create_tables(engine)
    logger.info("Login service DB ready")
    yield
    await engine.dispose()


app = FastAPI(
    title="MyStore Login Service",
    description="Auth microservice: register / login / JWT verify",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "login"}


if __name__ == "__main__":
    if sys.platform == "win32":
        workers = 1
    else:
        workers = 1

    uvicorn.run(
        "login_service.main:app",
        host=settings.UVICORN_HOST,
        port=settings.UVICORN_PORT,
        workers=workers,
        reload=settings.UVICORN_RELOAD,
        loop="asyncio",
    )
