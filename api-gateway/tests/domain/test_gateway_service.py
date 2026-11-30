from unittest.mock import AsyncMock

import pytest

from app.domain.exceptions import StorageUnavailable
from app.domain.ports import StoragePort
from app.domain.services import GatewayItemService


@pytest.mark.asyncio
async def test_create_item_calls_storage() -> None:
    client = AsyncMock(spec=StoragePort)
    client.save_item.return_value = {"id": 1, "title": "ok", "body": ""}
    service = GatewayItemService(storage=client)
    data = await service.create_item(title="ok", body="")
    assert data["id"] == 1
    client.save_item.assert_awaited_once_with(title="ok", body="")


@pytest.mark.asyncio
async def test_create_item_empty_title_raises() -> None:
    client = AsyncMock(spec=StoragePort)
    service = GatewayItemService(storage=client)
    with pytest.raises(ValueError):
        await service.create_item(title="  ", body="x")
    client.save_item.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_item_propagates_storage_unavailable() -> None:
    client = AsyncMock(spec=StoragePort)
    client.get_item.side_effect = StorageUnavailable()
    service = GatewayItemService(storage=client)
    with pytest.raises(StorageUnavailable):
        await service.get_item(1)
