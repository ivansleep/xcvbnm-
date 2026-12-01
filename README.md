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
