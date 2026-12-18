import asyncio
import time

# Корутина (определяется через async def)
async def fetch_data(source_id, delay):
    print(f"[Корутина {source_id}] Начала скачивание данных...")

    # Имитируем сетевую задержку.
    # await временно отдает управление обратно в Event Loop
    await asyncio.sleep(delay)

    print(f"[Корутина {source_id}] Данные успешно получены!")
    return f"Данные из источника {source_id}"

async def main():
    start_time = time.time()

    # Запускаем три корутины параллельно в одном цикле событий (Event Loop)
    results = await asyncio.gather(
        fetch_data("API_1", 2),
        fetch_data("API_2", 3),
        fetch_data("DB_3", 1)
    )

    end_time = time.time()
    print(f"\nВсе данные получены: {results}")
    # ! Время выполнения равно времени выполнения самой долгой корутины
    print(f"Общее время выполнения: {end_time - start_time:.2f} сек.")

# Запуск главного цикла событий
asyncio.run(main())

# ______________Multiprocessing_______________
import multiprocessing
import time

# Функция для тяжелых вычислений (CPU-bound)
def compute_square(number):
    print(f"[Процесс {multiprocessing.current_process().name}] считает для {number}")
    result = sum(i * i for i in range(number))
    print(f"[Процесс {multiprocessing.current_process().name}] закончил расчет")
    return result

if __name__ == "__main__":
    # Создание пула процессов (по умолчанию равен количеству ядер CPU)
    with multiprocessing.Pool() as pool:
        numbers = [10_000_000, 11_000_000, 12_000_000]

        # Параллельное выполнение функции для списка аргументов
        results = pool.map(compute_square, numbers)

    print(f"Результаты вычислений: {results}")


# ________________Threading____________________
import threading
import time

# Функция, которую будет выполнять каждый поток
def worker(name, delay):
    print(f"[Поток {name}] запущен")
    time.sleep(delay)  # Имитация I/O-операции (ожидание)
    print(f"[Поток {name}] завершен")

# Создание потоков
thread1 = threading.Thread(target=worker, args=("A", 2))
thread2 = threading.Thread(target=worker, args=("B", 3))

# Запуск потоков
thread1.start()
thread2.start()

# Ожидание завершения потоков в главном скрипте
thread1.join()
thread2.join()

print("Все потоки завершили работу")


# --------------------------Fast API example-------------
import asyncio
from fastapi import FastAPI
import httpx

app = FastAPI(title="Async FastAPI Demo")

# Имитация асинправной функции для работы с базой данных
async def fake_db_query(user_id: int):
    # Вместо time.sleep() используем asyncio.sleep(), чтобы не блокировать поток
    await asyncio.sleep(0.5)
    return {"user_id": user_id, "name": f"User_{user_id}", "status": "active"}

# Асинхронный эндпоинт
@app.get("/user/{user_id}")
async def get_user_data(user_id: int):
    # 1. Делаем асинхронный запрос к «базе данных»
    db_data = await fake_db_query(user_id)

    # 2. Делаем асинхронный запрос к внешнему API через httpx
    # Используем async with для управления контекстом асинхронного клиента
    async with httpx.AsyncClient() as client:
        # Пока ожидается ответ от этого URL, сервер обрабатывает запросы других пользователей
        response = await client.get("https://httpbin.org")
        external_api_status = response.json().get("url")

    # 3. Объединяем результаты и отдаем пользователю
    return {
        "profile": db_data,
        "external_service_url": external_api_status,
        "message": "Данные успешно собраны асинхронно!"
    }

""" Lifespan, Depends"""

@asynccontextmanager
async def lifespan(app: FastAPI):
    # При старте сервера создаем ОДИН глобальный пул на всё приложение
    pool = await database_library.create_pool("postgresql://...")

    # Сохраняем его в специальное хранилище `app.state`, чтобы к нему был доступ
    app.state.db_pool = pool

    yield  # Здесь приложение работает и принимает запросы

    # При остановке сервера закрываем пул
    await pool.close()

app = FastAPI(lifespan=lifespan)


# 2. DEPENDS: Управляет сессией для каждого отдельного HTTP-запроса
async def get_db(request: Request):
    # Достаем глобальный пул, который бережно создал lifespan
    pool = request.app.state.db_pool

    # Берем одну сессию из пула для текущего юзера
    async with pool.acquire() as connection:
        yield connection  # Отдаем соединение в эндпоинт
        # Как только эндпоинт отработал, async with автоматически
        # вернет соединение обратно в пул.


# 3. ЭНДПОИНТ: Просто использует то, что ему подготовил Depends
@app.get("/users/{user_id}")
async def get_user(user_id: int, db = Depends(get_db)):
    # db — это чистое, готовое соединение, выделенное под этот запрос
    user = await db.fetch_row("SELECT * FROM users WHERE id = \$1", user_id)
    return user

# Точка входа для запуска сервера напрямую через Python
if __name__ == "__main__":
    import uvicorn
    # Запуск сервера на localhost, порт 8000
    uvicorn.run("main.py:app", host="127.0.0.1", port=8000, reload=True)