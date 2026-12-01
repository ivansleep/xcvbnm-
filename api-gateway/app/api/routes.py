import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas import ItemCreate, ItemResponse
from app.domain.exceptions import StorageUnavailable
from app.domain.services import GatewayItemService

logger = logging.getLogger(__name__)
router = APIRouter()


def get_gateway_service() -> GatewayItemService:
    # Переопределяется в main.py через dependency_overrides.
    raise RuntimeError("GatewayItemService dependency is not configured")


@router.post("/items", response_model=ItemResponse, status_code=201)
async def create_item(
    payload: ItemCreate,
    service: GatewayItemService = Depends(get_gateway_service),
) -> ItemResponse:
    try:
        data = await service.create_item(title=payload.title, body=payload.body)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except StorageUnavailable:
        raise HTTPException(status_code=503, detail="storage service temporarily unavailable") from None
    logger.info("item created through gateway id=%s", data["id"])
    return ItemResponse(**data)


@router.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: int,
    service: GatewayItemService = Depends(get_gateway_service),
) -> ItemResponse:
    try:
        data = await service.get_item(item_id)
    except StorageUnavailable:
        raise HTTPException(status_code=503, detail="storage service temporarily unavailable") from None
    if data is None:
        raise HTTPException(status_code=404, detail="item not found")
    return ItemResponse(**data)
