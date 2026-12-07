# AI Support

Сервис подсказок для операторов поддержки: **FastAPI** (backend) + **React/Vite** (frontend).

```
.
├── backend/              # FastAPI + SQLAlchemy + SQLite (FTS5)
├── frontend/             # React 19 + TypeScript + Vite
├── docker-compose.yml    # запуск всего проекта одной командой
├── .env.example
└── .github/workflows/ci.yml
```

## Быстрый старт (Docker)

```bash
cp .env.example .env
docker compose up --build
```

- Приложение: http://localhost:8080
- Swagger API: http://localhost:8000/api/v1/docs

База создаётся автоматически при первом старте backend и хранится в docker-volume `backend-data`.

## Локальная разработка (без Docker)

Нужны Python ≥ 3.11 и Node ≥ 20. Два терминала:

**Backend**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload    # http://127.0.0.1:8000
```

**Frontend**
```bash
cd frontend
npm ci
cp .env.example .env
npm run dev                      # http://localhost:5173
```

Vite проксирует `/api/v1` на `http://127.0.0.1:8000` (см. `frontend/vite.config.ts`), поэтому CORS в dev не мешает.

## Переменные окружения

| Переменная | Где | По умолчанию |
|---|---|---|
| `DATABASE_URL` | backend | `sqlite:///./data/app.db` |
| `CORS_ORIGINS` | backend | `http://localhost:5173` |
| `LLM_MODE` | backend | `mock` |
| `LLM_MODEL` | backend | `gpt-4o-mini` |
| `API_PROXY_TARGET` | frontend (dev) | `http://127.0.0.1:8000` |
| `VITE_API_BASE_URL` | frontend | `/api/v1` |

## CI

GitHub Actions (`.github/workflows/ci.yml`) на каждый push/PR: ruff + smoke-тест backend, lint + build frontend, сборка docker-образов.
