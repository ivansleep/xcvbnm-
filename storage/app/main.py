# Точка сборки storage: DI, запуск FastAPI и healthcheck.
import logging
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI, HTTPException

from app.api.routes import get_item_service, router
from app.config import settings
from app.domain.services import ItemService
from app.storage.repository import InMemoryItemRepository

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # При старте проверяем, что БД доступна (для docker-compose)
    try:
        conn = await asyncpg.connect(settings.database_url)
        await conn.close()
        logger.info("database connection established")
    except Exception as exc:
        logger.error("database connection failed: %s", exc)
        # В реальном проекте здесь можно упасть, но для ЛР мы просто логируем
    yield
    logger.info("storage shutting down")


app = FastAPI(title="storage", lifespan=lifespan)

# Сборка зависимостей: единственное место, где известны все слои.
_repo = InMemoryItemRepository()
_service = ItemService(repo=_repo)

app.dependency_overrides[get_item_service] = lambda: _service
app.include_router(router)


@app.get("/health")
async def health():
    # Упрощенный healthcheck для docker-compose
    return {"status": "ok"}
