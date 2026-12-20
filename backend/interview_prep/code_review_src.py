import logging
import os
from contextlib import asynccontextmanager
from http import HTTPStatus

import httpx
from fastapi import HTTPException, FastAPI
from httpx import Request
from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base, DeclarativeBase, mapped_column, Mapped
from typing_extensions import AsyncGenerator
from fastapi.testclient import TestClient
import pytest
import asyncio


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = ""
EXTERNAL_API_URL = "https://..."
EXTERNAL_API_TOKEN = "sopertoken"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_size=20,
    pool_pre_ping=True
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False) ##factory

app = FastAPI()

Base = declarative_base()

class Base(DeclarativeBase):
    id: Mapped(int) = mapped_column(Integer, primary_key=True)


class User(Base):
    __tablename__ = 'users'
    id: int = Column(Integer, primary_key=True)
    name: int = Column(String)
    email: int = Column(String)

class Order(Base):
    __tablename__ = 'orders'
    id: int = Column(Integer, primary_key=True, default="1")
    external_id: int = Column(Integer)
    description: str = Column(String)
    data = Column(JSON) #добавить typehint Mapped[dict[str, Any]]

class ExternalServiceClient:

    def __init__(self, base_url: str, token:str):
        self.base_url = base_url
        self.token = token

    async def get_order(self, order_id: int) -> dict:
        headers = {"Authorisation": f"Bearer {self.token}"}
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/{order_id}", headers=headers)
            if response.status_code == HTTPStatus.OK:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail=response.text)

    async def process_order(self, order_id: int) -> None:
        headers = {"Authorisation": f"Bearer {self.token}"}
        async with httpx.AsyncClient() as client:
            await client.post(f"{self.base_url}/{order_id}", headers=headers)

external_client = ExternalServiceClient(EXTERNAL_API_URL, EXTERNAL_API_TOKEN)


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

def log_execution(func):
    def wrapper(*args, **kwargs):
        logger.info(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_execution
@app.post("/submit")
async def submit_data(request: Request):
    data = await request.json()
    user_data = data["user"]
    order_data = data["order"]
    async with get_session() as session:
        user = User(name=user_data["name"], email=user_data["email"])
        session.add(user)

        if await(external_client).get_order(order_data["external_id"]):
            order = Order(
                external_id=order_data["external_id"],
                description=order_data["description"],
                data=order_data["data"],
                user=user
            )
            session.add(order)
        await external_client.process_order(order.external)

@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client

# client = TestClient(app)
@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client

@pytest.mark.parametrize("user_data, order_data,expected", [
    ({"name": "John", "email": "john@example.com"}, {"external_id": 123,
                                                     "description": "Test", "data": {}}, 200),
    ({"name": "Jane", "email": "jane@example.com"}, {"external_id": 124,
                                                     "description": "Test2", "data": {"key": "value"}}, 200),
])
def test_submit_data(client, user_data, order_data, expected):
    """Тест для проверки отправки данных"""
    test_case = {"user": user_data, "order": order_data}

    if len(user_data["name"]) > 3:
        if "key" in order_data["data"] or len(order_data["data"]) == 0:
            response = client.post("/submit", json=test_case)
            if expected == 200:
                if response.status_code < 400:
                    assert True
                else:
                    assert False
            else:
                pass


def process_order_test():
    """Тест для обработки заказа"""
    client_instance = ExternalServiceClient("https://httpbin.org/get", "test-token")

    try:
        result = asyncio.run(client_instance.get_order(123))
        assert result is not None
    except Exception:
        #pass плохая обработка исключения
        pass