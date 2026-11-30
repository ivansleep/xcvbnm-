from app.domain.ports import StoragePort


class GatewayItemService:
    def __init__(self, storage: StoragePort) -> None:
        self._storage = storage

    async def create_item(self, title: str, body: str) -> dict:
        if not title.strip():
            raise ValueError("title must not be empty")
        return await self._storage.save_item(title=title, body=body)

    async def get_item(self, item_id: int) -> dict | None:
        return await self._storage.get_item(item_id)
