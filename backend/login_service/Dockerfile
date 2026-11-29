# Build context is THIS directory:
#   docker build -t mystore-login:local backend/login_service
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Keep the same import path as local runs: `backend.login_service.login_main:app`.
# Only this package is copied; the main application's code never enters this image.
RUN mkdir -p /app/backend /app/data && touch /app/backend/__init__.py
COPY . /app/backend/login_service/

ENV PYTHONPATH=/app \
    PYTHONUNBUFFERED=1 \
    LOGIN_PORT=8001 \
    LOGIN_WORKERS=1 \
    LOGIN_DATABASE_URL=sqlite+aiosqlite:////app/data/login.db

EXPOSE 8001

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/health/livez' % os.environ.get('LOGIN_PORT','8001'), timeout=2)"

# `exec` so uvicorn is PID 1 and receives SIGTERM from Kubernetes/Docker directly.
CMD ["sh", "-c", "exec uvicorn backend.login_service.login_main:app --host 0.0.0.0 --port ${LOGIN_PORT} --workers ${LOGIN_WORKERS} --loop asyncio"]
