# Точка сборки storage: DI и запуск FastAPI.
import logging

from fastapi import FastAPI

from app.api.routes import get_item_service, router
from app.config import settings
from app.domain.services import ItemService
from app.storage.repository import InMemoryItemRepository

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(title="storage")

# Сборка зависимостей: единственное место, где известны все слои.
_repo = InMemoryItemRepository()
_service = ItemService(repo=_repo)

app.dependency_overrides[get_item_service] = lambda: _service
app.include_router(router)
