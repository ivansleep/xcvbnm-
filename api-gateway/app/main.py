import logging

from fastapi import FastAPI

from app.api.routes import get_gateway_service, router
from app.config import settings
from app.domain.services import GatewayItemService
from app.storage.storage_client import HttpStorageClient

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(title="api-gateway")

# Сборка зависимостей: единственное место, где известны все слои.
_client = HttpStorageClient(
    base_url=settings.storage_base_url,
    timeout=settings.storage_timeout,
)
_service = GatewayItemService(storage=_client)

app.dependency_overrides[get_gateway_service] = lambda: _service
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok"}
