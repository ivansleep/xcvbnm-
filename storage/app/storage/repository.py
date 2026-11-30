# Адаптер порта ItemRepository: in-memory dict.
from app.domain.models import Item


class InMemoryItemRepository:
    def __init__(self) -> None:
        self._data: dict[int, Item] = {}
        self._counter: int = 0

    def next_id(self) -> int:
        self._counter += 1
        return self._counter

    def save(self, item: Item) -> Item:
        self._data[item.id] = item
        return item

    def get(self, item_id: int) -> Item | None:
        return self._data.get(item_id)
