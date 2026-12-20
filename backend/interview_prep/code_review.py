# https://drive.google.com/file/d/1WYQ3z7-VThiqzVu3XhNsqI2Bpu9Yp4ft/view

import asyncio ## главная либа которая работает с коррутинами
import httpx ##
import pytest ##одна из либ для тестов (помимо нее unittest ...)
from unittest.mock import AsyncMock, patch #added for MOck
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

logging.basicConfig(level=logging.INFO) ##устанавливаем минимальный уровень вложенности (выводим ERROR, WARNING, CRITICAL, INFO. DEBUG - игнорируем) - INFO:root:Текст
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
                                       ## и передавать это из env (os.getenv() os.environ[]) файлика или Kuber secret или лучше - Pydantic settings
EXTERNAL_API_URL = "https://..."
EXTERNAL_API_TOKEN = "sopertoken" ## тут мы видим что внешний API использует JWT авторизацию и аутентификацию.
                                  ## Лучше вынести в окужение.

engine = create_async_engine(DATABASE_URL, echo=True) ##создаем асинхронный движок, он управляет пулом соединений к БД
                                                     # тут echo=True поэтому все запросы буду выводится в консоль ( -производительность и конфиденциальность) !ЛУЧШЕ ВЫНЕСТИ В env
                                                     ## Возможен конфликт с уже подключенным logger - дублирование
                                                      ## упомянуть про pool_size и pool_pre_ping=True - проверяет живо ли соединение перед тем как отдать в работу
#лучше AsyncSessionLocal
SessionLocal = async_sessionmaker(engine, expire_on_commit=False) #Фабрика асинхронных сессий. Когда вызывается SessionLocal создается новая асинхронная сессия
                                                                                # держим соединение после commit - изменяем дефолтную настройку sqalchemy
                                                                                # объекты не протухают после коммит и не требуют нового запроса к БД - критично для async.
                                                                                # упомянуть про autoflush

Base = declarative_base() #базовый класс для всех ORM моделей
                          # устаревший - лучше class Base(DeclarativeBase) : ...

## Обычная SQAlchemy модель, задаем имя таблицы в БД, типы с typehints для Pydantic валидации в будущем
## Так же в поляж можем добавить index, nullable, default, unique
## mapped_column() - более новый вид SQAlchemy 2.0 + Mapped[int] - поддерживает валидацию без плагинов
class User(Base):
    __tablename__ = 'users' #имя таблицы в БД
    id: int = Column(Integer, primary_key=True) ## можно аннотацию Mapped[int] и тогде не надо указывать тип внутри
                                                ## лучше добавить nullable, unique, index
                                                ## я бы сделала тип uuid + default=uuid.uuid4 - генерирует на стороне Питона
    name: str = Column(String)
    email: str = Column(String)

class Order(Base):
    __tablename__ = 'orders'
    id: int = Column(Integer, primary_key=True)
    external_id: int = Column(Integer) ##тут наверное должен быть ForeignKey("user.id") + упомянуть ondelete поведение + index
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
        # Упомянуть про timeout в httpx - 5 sec чтобы не положить сервер
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/{order_id}", headers=headers)
            if response.status_code == HTTPStatus.OK: #лучше responce.raise_for_status
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail=response.text) ##можем еще передать headers

#я бы обернула в try/catch этот POST запрос + finally. Потому что не проверяется статус ответа например Success (200, 201)
## или response.raise_for_status() - если ответ 4** или 5** тут сразу сработает исключение
    async def process_order(self, order_id: int) -> None:
        headers = {"Authorization": f"Bearer {self.token}"}
        async with httpx.AsyncClient() as client: #не создавать клиента на каждый запрос - сильно бьет по производительности.
                                                # лучше хранить на уровне класса self.ext_client = https.AsyncClient()
            await client.post(f"{self.base_url}/{order_id}", headers=headers)

#глобальный экземпляр клиента на уровне модуля - синглтон
external_client = ExternalServiceClient(EXTERNAL_API_URL, EXTERNAL_API_TOKEN)

#упомянуть про 2 вида: декоратор и класс-декоратор
##превращает асинхронный генератор в асинхронный контекстный менеджер
@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    session = SessionLocal() #новая асинхронная сессия
    #я бы тут добавила except
    try:
        yield session ##раздаём асинхронную сессию. рассказать про yield
    finally:
        session.close() ##нужно добавить await
#а лучше тут использовать async with SessionLocal() as session - тогда сессия сама закроется

#использовала бы @wraps потому что он сохранеяет метаданные функции
def log_execution(func):
    def wrapper(*args, **kwargs):
        logger.info(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

#проблема - синхронный wrapper для асинхронной функции
# почему тут не используется Middleware для логирования
#самая главная ошибка - порядок декораторов, нужно @app.post выполнится раньше декоратора и декоратор не сработает - поменять местами.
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
                                                            ## + критично - если order не вернется - у нас не сработает эта строка- добавить if

    # нет return!

#переписать на фикстуру
client = TestClient(app)
#так лучше
@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client

##параметризированный тест
'''
 Фикстура - в тестировании — это заранее подготовленное состояние среды или набор данных, который делает запуск тестов предсказуемым и повторяемым.
Проще говоря, это «стартовая площадка» (этап Arrange): она поднимает нужные объекты, базы или файлы до теста и прибирает за собой после.
'''
@pytest.mark.parametrize("user_data,order_data,expected", [
    ({"name": "John", "email": "john@example.com"}, {"external_id": 123,
                                                     "description": "Test", "data": {}}, 200),
    ({"name": "Jane", "email": "jane@example.com"}, {"external_id": 124,
                                                     "description": "Test2", "data": {"key": "value"}}, 200),
])
def test_submit_data(user_data, order_data, expected):
    """Тест для проверки отправки данных"""
    test_case = {"user": user_data, "order": order_data}

    #if внутри теста - антипаттерн
    if len(user_data["name"]) > 3:
        if "key" in order_data["data"] or len(order_data["data"]) == 0:
            #тест на реальный эндпоинт в юнит, интеграционных тестах - нужно мокать (подменять)
            response = client.post("/submit", json=test_case)
            #очень странная логика
            ##assert response.status_code == expected, "Error"
            if expected == 200:
                if response.status_code < 400:
                    assert True
                else:
                    assert False
            else:
                pass
    #Лучше вот так а не с if else
    assert client.post("/submit", json=test_case) == 200, "Error in '/submit' query" #added

# неправильное название ф-ии долдно быть test_*
# не соотв названию
# не async а внутри асинхронный вызов
@pytest.mark.asyncio #!! added for async
def process_order_test():
    """Тест для обработки заказа"""
    #в тесте плохо вызывать внешнгие API - лучше смокать
    client_instance = ExternalServiceClient("https://httpbin.org/get", "test-token") #непонятный URL
    #лучше так
    mock_post = AsyncMock()

    try:
        result = asyncio.run(client_instance.get_order(123))
        assert result is not None
    except Exception:
        ## добавить assert
        pass