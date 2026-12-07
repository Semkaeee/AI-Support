# AI Support

Сервис подсказок для операторов поддержки. Оператор вводит текст обращения клиента — система определяет категорию, подбирает статьи из базы знаний и предлагает черновик ответа.

- **backend** — FastAPI, SQLAlchemy, SQLite (FTS5)
- **frontend** — React 19, TypeScript, Vite

```
.
├── backend/                 # API (Python)
│   ├── app/                 # код приложения
│   ├── tests/               # pytest
│   └── .env.example
├── frontend/                # SPA (Node)
│   └── .env.example
├── docker-compose.yml       # весь проект одной командой
├── .env.example             # конфиг для docker compose
└── .github/workflows/ci.yml
```

## Требования

| Инструмент | Версия | Нужен для |
|---|---|---|
| Python | ≥ 3.11 | backend |
| Node.js | ≥ 20 | frontend |
| Docker Desktop | любая свежая | запуск через compose (опционально) |

## Конфигурация

Реальные `.env` файлы в репозиторий **не коммитятся** (они в `.gitignore`). В репозитории лежат только примеры без секретов — скопируй их и при необходимости поправь.

**Linux / macOS**
```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

**Windows (PowerShell)**
```powershell
copy .env.example .env
copy backend\.env.example backend\.env
copy frontend\.env.example frontend\.env
```

### Переменные backend (`backend/.env`)

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `DATABASE_URL` | строка подключения SQLAlchemy | `sqlite:///./data/app.db` |
| `CORS_ORIGINS` | разрешённые origin через запятую | `http://localhost:5173` |
| `LLM_MODE` | `mock` — заглушка без внешних вызовов | `mock` |
| `LLM_MODEL` | имя модели (информационное) | `gpt-4o-mini` |

Если появятся ключи внешних сервисов (например, `OPENAI_API_KEY`), добавляй их только в локальный `.env` или в GitHub Secrets, а в `.env.example` — пустым значением.

### Переменные frontend (`frontend/.env`)

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `VITE_API_BASE_URL` | базовый путь API | `/api/v1` |
| `API_PROXY_TARGET` | куда Vite проксирует `/api/v1` в dev | `http://127.0.0.1:8000` |

> Всё с префиксом `VITE_` попадает в браузерный бандл и видно любому пользователю. Секреты туда класть нельзя.

## Запуск API

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/api/v1/docs
- Проверка: `GET http://127.0.0.1:8000/api/v1/health` → `{"status": "ok", ...}`

База создаётся автоматически при старте (`data/app.db`).

> Windows: если PowerShell блокирует `Activate.ps1`, выполни один раз
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Запуск фронтенда

В отдельном терминале (API должен быть запущен):

```bash
cd frontend
npm ci
npm run dev
```

Приложение: http://localhost:5173. Запросы `/api/v1/*` Vite проксирует на backend, поэтому CORS в разработке не мешает.

Production-сборка и предпросмотр:
```bash
npm run build
npm run preview
```

## Запуск всего через Docker

```bash
cp .env.example .env
docker compose up --build
```

- Приложение: http://localhost:8080
- Swagger: http://localhost:8000/api/v1/docs

Данные SQLite хранятся в docker-volume `backend-data`. Сбросить базу: `docker compose down -v`.

## Тесты и проверки

**Backend**
```bash
cd backend
pytest -q        # тесты (используют временную БД, ваши данные не затрагиваются)
ruff check .     # линтер
```

**Frontend** — автотестов пока нет, доступны статические проверки:
```bash
cd frontend
npm run lint     # ESLint
npm run build    # проверка типов (tsc) + сборка
```

Те же проверки запускаются в GitHub Actions на каждый push и pull request (`.github/workflows/ci.yml`).

## API

Базовый путь: `/api/v1`

| Метод | Путь | Статус |
|---|---|---|
| GET | `/health` | реализовано |
| POST | `/requests/analyze` | реализовано (mock-ответ) |
| POST | `/knowledge/articles` | реализовано |
| GET | `/requests/{id}` | нужно для фронтенда, **ещё нет** |
| POST | `/requests/{id}/feedback` | нужно для фронтенда, **ещё нет** |
| GET | `/knowledge/articles` | нужно для фронтенда, **ещё нет** |
| PUT / DELETE | `/knowledge/articles/{id}` | нужно для фронтенда, **ещё нет** |
| GET | `/analytics/summary` | нужно для фронтенда, **ещё нет** |

Пример запроса:
```bash
curl -X POST http://127.0.0.1:8000/api/v1/requests/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Не могу войти в аккаунт"}'
```

## Частые проблемы

| Симптом | Причина / решение |
|---|---|
| `failed to connect to the docker API` | не запущен Docker Desktop — запусти и дождись «Engine running» |
| Фронт открывается, но запросы падают | не запущен backend или не совпадает `API_PROXY_TARGET` |
| Ошибка CORS в браузере | добавь origin фронтенда в `CORS_ORIGINS` backend |
| `address already in use` | порт 8000 / 5173 / 8080 занят — останови другой процесс |
