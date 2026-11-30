# HTTP-роуты storage. Вызывают домен через DI.
import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas import ItemCreate, ItemResponse
from app.domain.services import ItemService

logger = logging.getLogger(__name__)
router = APIRouter()


def get_item_service() -> ItemService:
    # Переопределяется в main.py через dependency_overrides.
    raise RuntimeError("ItemService dependency is not configured")


@router.post("/items", response_model=ItemResponse, status_code=201)
def create_item(payload: ItemCreate, service: ItemService = Depends(get_item_service)) -> ItemResponse:
    try:
        item = service.create_item(title=payload.title, body=payload.body)
    except ValueError as exc:
        logger.warning("validation failed: %s", exc)
        raise HTTPException(status_code=422, detail=str(exc))
    logger.info("item created id=%s", item.id)
    return ItemResponse(id=item.id, title=item.title, body=item.body)


@router.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, service: ItemService = Depends(get_item_service)) -> ItemResponse:
    item = service.get_item(item_id)
    if item is None:
        logger.warning("item not found id=%s", item_id)
        raise HTTPException(status_code=404, detail="item not found")
    return ItemResponse(id=item.id, title=item.title, body=item.body)
