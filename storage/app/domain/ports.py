# Порт репозитория: интерфейс, который нужен домену.
from typing import Protocol

from app.domain.models import Item


class ItemRepository(Protocol):
    def save(self, item: Item) -> Item: ...
    def get(self, item_id: int) -> Item | None: ...
    def next_id(self) -> int: ...
