# Login microservice

Separate FastAPI app (own process, image, database, pod). It does not import anything from the
rest of `backend/` (enforced by `tests/unit/test_login_architecture.py`).

## Layers (hexagonal)

```
HTTP -> login_router.py        (HTTP, status codes)
          |
          v
        login_service.py       (core: register / login / verify; knows only the ports)
          |  depends on Protocols in login_ports.py
          v
   +------------------+-------------------------+----------------------+
   | AccountRepository|     PasswordHasher      |     TokenIssuer      |
   | login_db_interface| login_adapters.Scrypt.. | login_adapters.Jwt.. |
   +------------------+-------------------------+----------------------+
login_dependencies.py = composition root (the only place that picks adapters)
login_schemas.py = DTOs, login_models.py / login_database.py = own DB, login_config.py = own settings
```

## Endpoints

| Method | Path | Purpose |
| - | - | - |
| POST | `/auth/register` | create account (409 if e-mail exists) |
| POST | `/auth/login` | e-mail + password -> bearer JWT (401 on any failure) |
| POST | `/auth/verify` | token introspection for other services, always 200, check `valid` |
| GET | `/auth/me` | current account from `Authorization: Bearer <token>` |
| GET | `/health/livez`, `/health/startupz`, `/health/readyz` | Kubernetes probes |

`backend/auth_client.py` (main app) already calls `/auth/verify` and `/auth/me`.

## Run

Local (repo root):

```bash
python -m backend.login_service.login_main      # http://127.0.0.1:8001/docs
```

Settings are `LOGIN_*` env vars or `backend/login_service/.env` (see `.env.example`).
Always set `LOGIN_JWT_SECRET` outside local dev.

Docker:

```bash
docker build -t mystore-login:local backend/login_service
docker compose -f backend/docker-compose.yaml up login
```

Kubernetes: `k8s/09-login-service.yaml`, deployed by `.\k8s\deploy.ps1` as Deployment `mystore-login`
(1 replica, own PVC `login-sqlite-data`). In-cluster URL `http://mystore-login:8001`,
from the host `http://localhost:30801/docs`.

## Limits worth knowing

- SQLite -> 1 replica. For more, set `LOGIN_DATABASE_URL` to Postgres (add a driver to `requirements.txt`).
- Tables are created on startup (`LOGIN_AUTO_CREATE_TABLES`); there is no Alembic history for this service yet.
- No login rate limiting or token revocation yet.
