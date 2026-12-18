# https://drive.google.com/file/d/1WYQ3z7-VThiqzVu3XhNsqI2Bpu9Yp4ft/view

import asyncio ## главная либа которая работает с коррутинами
import httpx ##
import pytest ##одна из либ для тестов (помимо нее unittest ...)
from fastapi import FastAPI, HTTPException, Request #основная либа для работы с FastAPi сервисами - создание инстанса, Исключения, Для Rest API)
from fastapi.testclient import TestClient
from http import HTTPStatus ##для возвращения красивого response

## sqlalchemy - либа для работы с ORM. Упомянуть миграции - Alembic
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession ##импортируем именно async методы - движок и фабрика асинхронных сессий
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, JSON, ForeignKey ##для создания DataModel?? - упомянуть

from contextlib import asynccontextmanager ##асинхронный контекстный менеджер, обычно для безопасной работы с БД или Файлами или ...
import logging ##для логирования в CLI где запускаем instance приложения -  мы видим эти логи
from typing import AsyncGenerator ## ...

logging.basicConfig(level=logging.INFO) ##устанавливаем минимальный уровень вложенности (выводим ERROR, WARNING, CRITICAL, INFO. DEBUG - игнорируем)
                                        ##вижу потенциально проблему что в логах можем потеряться - лучше задать параметр format
                                        ## самая главная проблема - лучше задавать логирование на уровне Environment а не в коде (например конфиг который отдает .env.dev/.env.prod)
                                        ## пример - os.getenv("LOG_LEVEL", "INFO")
                                        ## внутри logging.basicConfig(level-..., format=...)
logger = logging.getLogger(__name__) ##через dunder метод задаём имя модуля из которого вызывается логгер. Благодаря этому будет видно из какого файла пришло сообщение

app = FastAPI() #создание инстанса приложения, можно передавать параметры типа Title, Description. Упомянуть про lifespan (например Redis Connection) и app.state

#константы, обычно для читаемости выносят вверх модуля или в отдельный файл если их много. В данном случае я бы вынесла это в .env файлик и не коммитила
#Так же упомянуть - os.environ[] - чтобы при запуске при отсутствии константы выбросилось исключение.
DATABASE_URL = "postgresql+asyncpg..." ##тут видим что это асинхронный Postgres локальный.
                                       ## Не понятно почему user password передаются сразу в строке - лучше использовать интерполяцию (для безопасности и расширяемости)
                                       ## и передавать это из env файлика или Kuber secret
EXTERNAL_API_URL = "https://..."
EXTERNAL_API_TOKEN = "sopertoken" ## тут мы видим что внещний API использует JWT авторизацию и аутентификацию.
                                  ## Лучше вынести в окужение.

engine = create_async_engine(DATABASE_URL, echo=True) ##создаем асинхронный движок, тут echo=True поэтому все запросы буду выводится в консоль ( -производительност и конфиденциальность)
                                                      ## упомянуть про pool_size и pool_pre_ping=True
#лучше AsyncSessionLocal
SessionLocal = async_sessionmaker(engine, expire_on_commit=False) #Фабрика асинхронных сессий.
                                                                                # держим соединение после commit - изменяем дефолтную настройку sqalchemy
                                                                                # объекты не протухают после коммит и не требуют нового запроса к БД - критично для async.
                                                                                # упомянуть про autoflush

Base = declarative_base() #базовый класс для всех ORM моделей
                          # устаревший - лучше class Base(DeclarativeBase) : ...

## Обычная SQAlchemy модель, задаем имя таблицы в БД, типы с typehints для Pydantic валидации в будущем
## Так же в поляж можем добавить index, nullable, default
## mapped_column() - более новый вид SQAlchemy 2.0
class User(Base):
    __tablename__ = 'users' #имя таблицы в БД
    id: int = Column(Integer, primary_key=True) ## можно аннотацию Mapped[int]
    name: str = Column(String)
    email: str = Column(String)

class Order(Base):
    __tablename__ = 'orders'
    id: int = Column(Integer, primary_key=True)
    external_id: int = Column(Integer) ##тут наверное должен быть ForeignKey + упомянуть ondelete поведение + index
    description: str = Column(String)
    data = Column(JSON) ##JSONB быстрее


class ExternalServiceClient:

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token

    async def get_order(self, order_id: int) -> dict:
        headers = {"Authorization": f"Bearer {self.token}"}
        # получение заказа из стороннего сервиса по order_id - асинхронный запрос
        # каждый раз создаем новый HTTP Client и безопасно закрываем - может быть избыточно тут и реализовывать такое в каждом из методов.
        # я бы сделала lifespan + сохранить в app.state + раздавать в Depends. Lifespan позволяет безопасно закрыть соединение.
        # + все параметры внутри (url, headers)
        # Упомянуть про timeout в AsyncClient
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/{order_id}", headers=headers)
            if response.status_code == HTTPStatus.OK: #лучше responce.raise_for_status
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail=response.text) ##можем еще передать headers

#я бы обернула в try/catch этот POST запрос + finally. Потому что не проверяется статус ответа например Success (200, 201)
## или raise_for_status()
    async def process_order(self, order_id: int) -> None:
        headers = {"Authorization": f"Bearer {self.token}"}
        async with httpx.AsyncClient() as client:
            await client.post(f"{self.base_url}/{order_id}", headers=headers)

#глобальный экземпляр клиента на уровне модуля - синглтон
external_client = ExternalServiceClient(EXTERNAL_API_URL, EXTERNAL_API_TOKEN)

#упомянуть про 2 вида: декоратор и класс-декоратор
@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    session = SessionLocal()
    #я бы тут добавила except
    try:
        yield session ##раздаём асинхронную сессию. рассказать про yield
    finally:
        session.close() ##нужно добавить await

#использовала бы @wraps потому что он сохранеяет метаданные функции
def log_execution(func):
    def wrapper(*args, **kwargs):
        logger.info(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

#проблема - синхронный wrapper для асинхронной функции
# почему тут не используется Middleware для логирования
#самая главная ошибка - порядок декроаторов, нужно @app.post выполнится раньше декоратора и декоратор не сработает - поменять местами.
@log_execution
@app.post("/submit")
async def submit_data(request: Request):
    data = await request.json()
    user_data = data["user"] ## небезопасное извлечение аттрибутов data.get("user", None) или Pydantic class
    order_data = data["order"] #add Pydantic- BaseModel
    async with get_session() as session:
        user = User(name=user_data["name"], email=user_data["email"])
        session.add(user) #отсутствует session.commit(). Изменения откатятся после закрытия сессии.

        #Вынести external_client в Dependency
        #вынести get_order из условия в переменную
        if await external_client.get_order(order_data["external_id"]):

            order = Order(
                external_id=order_data["external_id"], #add Pydantic
                description=order_data["description"],#add Pydantic
                data=order_data["data"],
                user=user #этого поля нет в БД - будет ошибка TypeError - invalid keyword argument for Order
            )
            session.add(order) # add session.commit()
        await external_client.process_order(order.external) #плохо держать внещний запрос внутри транзакции БД

    # нет return!

client = TestClient(app)
...