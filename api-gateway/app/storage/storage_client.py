# Адаптер порта StoragePort через httpx.
import logging

import httpx

from app.domain.exceptions import StorageUnavailable

logger = logging.getLogger(__name__)


class HttpStorageClient:
    def __init__(self, base_url: str, timeout: float) -> None:
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)

    async def save_item(self, title: str, body: str) -> dict:
        try:
            resp = await self._client.post("/items", json={"title": title, "body": body})
            resp.raise_for_status()
            return resp.json()
        except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPStatusError) as exc:
            logger.error("storage unavailable during save: %s", exc)
            raise StorageUnavailable("storage service is unavailable") from exc

    async def get_item(self, item_id: int) -> dict | None:
        try:
            resp = await self._client.get(f"/items/{item_id}")
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            return resp.json()
        except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPStatusError) as exc:
            logger.error("storage unavailable during get: %s", exc)
            raise StorageUnavailable("storage service is unavailable") from exc
