# Lab 5. Two Python microservices: api-gateway + storage

Two FastAPI services communicating over HTTP with layered architecture
and environment-based configuration.

## Structure

- storage/      - domain data owner (in-memory notes), port 8001
- api-gateway/  - external entrypoint, orchestrates storage, port 8000
- docs/architecture.md - interaction scheme and service boundaries
- scripts/demo_e2e.py  - end-to-end scenario

## Run storage (terminal 1)

    cd storage
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn app.main:app --port 8001

## Run api-gateway (terminal 2)

    cd api-gateway
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn app.main:app --port 8000

Windows activation: .venv\Scripts\activate

## End-to-end scenario

    curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d '{"title":"note","body":"hello"}'
    curl http://localhost:8000/items/1

Or run the script:

    python scripts/demo_e2e.py

## Resilience demo

Stop storage, then POST to gateway. Gateway returns 503 with
{"detail":"storage service temporarily unavailable"} and writes
an ERROR log line. No traceback.

## Tests

    cd storage && pytest
    cd api-gateway && pytest

## CI/CD (GitFlic)

Проект использует встроенный CI/CD GitFlic. Конфигурация находится в файле `gitflic-ci.yaml`.
Пайплайн состоит из 3 стадий:
1. **test**: ruff, mypy, pytest.
2. **build**: сборка Docker-образов и пуш в GitFlic Container Registry.
3. **deploy**: автоматический деплой на сервер по SSH.

Для работы деплоя в настройках репозитория (CI/CD -> Переменные) должны быть заданы:
- `REGISTRY_USER`
- `REGISTRY_PASSWORD`
- `SSH_PRIVATE_KEY`
- `DEPLOY_HOST`
- `DEPLOY_USER`

---

## 💡 Шпаргалка для защиты (Design Decisions)
ЗАПУСК docker compose up --build -d
Этот раздел объясняет ключевые архитектурные решения, принятые в проекте, что полезно знать при защите лабораторной работы.

### 1. Микросервисы и границы (ЛР5)
*   **Почему два сервиса?** `api-gateway` — это единая точка входа (валидация, отказоустойчивость). `storage` — владелец данных. Это позволяет масштабировать и релизить их независимо.
*   **Слои и зависимости:** Используется паттерн "Порты и Адаптеры". Зависимости направлены строго внутрь: `api -> domain <- storage`. Слой `domain` (бизнес-логика) ничего не знает про FastAPI или базу данных, он работает только через интерфейсы (`Protocol`).
*   **Dependency Injection:** Сборка всех зависимостей происходит в `main.py`. Это позволяет в тестах подменять реальный HTTP-клиент или БД на `Mock`/`AsyncMock`.

### 2. Docker и Docker Compose (ЛР6)
*   **Multi-stage сборка:** В `Dockerfile` используются две стадии (`builder` и `runtime`). В `runtime` копируется только готовое виртуальное окружение (`/opt/venv`), без компиляторов и кэша `pip`. Это уменьшает размер образа и повышает безопасность.
*   **Безопасность:** Приложение запускается не от `root`, а от созданного пользователя `app` (`USER app`).
*   **Сеть Compose:** Контейнеры общаются по именам сервисов (`db`, `storage`), а не по `localhost`. Docker Compose создает для этого внутреннюю сеть и DNS.
*   **Healthcheck и `depends_on`:** Чтобы избежать гонки при старте, используется `condition: service_healthy`. `storage` стартует только после готовности БД, а `gateway` — после готовности `storage`.
*   **Volume:** Для базы данных используется именованный том `pgdata`. Это гарантирует, что данные не пропадут при перезапуске контейнера.

### 3. CI/CD (GitHub Actions)
*   **CI (Continuous Integration):** На каждый `push` GitHub Actions запускает чистую среду (venv), устанавливает зависимости, прогоняет линтер (`ruff`), тесты (`pytest`) и собирает Docker-образы. Если хоть один шаг падает (красный крестик), код не проходит проверку.
*   **CD (Continuous Deployment):** В файле `.github/workflows/ci.yml` описана стадия `deploy-to-server`. Она запускается только после успешного CI и только для ветки `main`. В реальном проекте эта стадия подключается по SSH к серверу и делает `docker compose up -d`, но для учебных целей настроена эмуляция.

### 4. Конфигурация и Секреты
*   **12-факторное приложение:** Все настройки (порты, адреса, таймауты) читаются из переменных окружения через `pydantic-settings`. Никаких паролей или адресов в коде.
*   **Безопасность в Git:** Файл `.env` добавлен в `.gitignore` и `.dockerignore`, чтобы секреты не попадали в репозиторий или образ. В репозитории лежит только шаблон `.env.example`.
