### Dependency injection

* [ ] Creating async session engine for DB connection
  sqlalchemy.ext.asyncio -> create_async_engine ()  
  async_sessionmaker(engine, *args)
* [ ] @asynccontextmanager and async def + async with + yield DIFFERENCE
  FastAPI automatically treats generator dependencies with yield as context managers under the hood, 
  opening the session before your route runs and closing it afterward.

* [ ] SQLite PRAGMA commands
  foreign_keys=ON: Enforces relational integrity (SQLite turns this off by default)
  journal_mode=WAL
  busy_timeout=30000: Tells SQLite to wait up to 30 seconds for a lock to clear before throwing a "database is locked" error.
  synchronous=NORMAL: Provides a good balance between safety and write performance when using WAL mode

* [ ] what is @event.listens_for()
   in general it sets up functional HOOK.
   example with SQLite:
     @event.listens_for(engine.sync_engine, "connect")
     def _sqlite_on_connect(dbapi_connection, _connection_record) -> None:
      
     It hooks up at every new DB connection and executes code inside.
    
* [ ] self.session.flush() self.session.execute() разница

* [ ] 
mapped_column(Integer, primary_key=True, index=True)
and
Column(Integer, primary_key=True, index=True)


mapped_column() (SQLAlchemy 2.0+) - new standart
Integrates with Mapped[int] so your IDE knows user.id is an int.

* [ ] Что произойдёт, если внутри эндпоинта вызвать `async def`-функцию без `await`, и где вообще допустим `await`?
* [ ] Как вы решаете, объявить эндпоинт через `async def` или через обычный `def`?
все зависит от библиотеки внутри, если она IO и поддерживает асинхронные вызовы - ставим async
если библиотека дергает БД или файловую систему и await не поддерживает - обычный def
* [ ] Эндпоинт делает тяжёлую обработку изображений, и вы решили сделать его `async def`, чтобы ускорить. Поможет ли это и почему?
это CPU-bound задача. Тут нужен параллелизм - несколько процессов.
* [ ] У вас в API есть вызовы PostgreSQL, SQS и Kafka и есть участок с тяжёлыми вычислениями. Как вы разделите их по типу нагрузки и что это изменит в реализации?
* [ ]Зависимость с `yield` открывает сессию БД. Внутри неё стоит `try/except`, и однажды клиенты начали получать 500 без единой записи в логах. В чём может быть причина?
Because Fast API doesn't see HTTPException inside function with yield - you need to raise to the more highest level + implement finally all the time
* [ ] Что произойдёт, если исключение возникнет уже в фоновой задаче, запущенной после отправки ответа?
* [ ] Когда вы бы использовали `Depends(..., scope="function")` вместо поведения по умолчанию и какие ограничения это накладывает на подзависимости?
  scope="request" - yield inside depend function executes after response to the client
  scope="function" - finishes before response sending 
  ! Подзависимости зависимости со scope="request" тоже должны быть "request". Зависимость со scope="function" может иметь подзависимости с любым из двух значений.
* Допустим, зависимость `c` использует значение зависимости `b`, а та использует `a`. В каком порядке выполнится завершающий код и почему это важно?
a>b>c???
*  [ ] Вам нужен единый формат ошибок для всего сервиса, включая ошибки валидации запроса. Как вы это организуете и на что обратите внимание?
   Регистрирую глобальные обработчики через @app.exception_handler(). Для валидации заменяю обработчик RequestValidationError, а для HTTP-ошибок обработчик HTTPException. Обработчик HTTPException регистрирую на версию из Starlette (StarletteHTTPException), потому что тогда он перехватит и исключения, которые поднимает внутренний код Starlette. В коде при этом поднимаю FastAPI-версию, она принимает в detail любые JSON-совместимые данные. При ответе на RequestValidationError не превращаю его целиком в строку: так можно раскрыть имя файла и строку. Вместо этого разбираю exc.errors() по отдельности, а exc.body использую для логирования.
* Как дополнить стандартное поведение, например добавить логирование, не переписывая стандартный ответ с нуля? 
Decorators?