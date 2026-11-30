# Бизнес-логика storage: правила предметной области без I/O.
from app.domain.models import Item
from app.domain.ports import ItemRepository


class ItemService:
    def __init__(self, repo: ItemRepository) -> None:
        # Зависимость приходит снаружи (DI).
        self._repo = repo

    def create_item(self, title: str, body: str) -> Item:
        # Доменное правило: заголовок не может быть пустым.
        if not title.strip():
            raise ValueError("title must not be empty")
        item = Item(id=self._repo.next_id(), title=title, body=body)
        return self._repo.save(item)

    def get_item(self, item_id: int) -> Item | None:
        return self._repo.get(item_id)
