# Domain tests for storage: no network, no FastAPI.
from unittest.mock import Mock

import pytest

from app.domain.models import Item
from app.domain.ports import ItemRepository
from app.domain.services import ItemService


def test_create_item_with_empty_title_raises() -> None:
    repo = Mock(spec=ItemRepository)
    service = ItemService(repo=repo)
    with pytest.raises(ValueError):
        service.create_item(title="   ", body="x")
    repo.save.assert_not_called()


def test_create_item_saves_to_repo() -> None:
    repo = Mock(spec=ItemRepository)
    repo.next_id.return_value = 7
    # Указываем, что сохранение возвращает переданный объект
    repo.save.side_effect = lambda item: item
    
    service = ItemService(repo=repo)
    item = service.create_item(title="ok", body="text")
    
    assert isinstance(item, Item)
    assert item.id == 7
    repo.save.assert_called_once()


def test_get_item_returns_none_when_missing() -> None:
    repo = Mock(spec=ItemRepository)
    repo.get.return_value = None
    service = ItemService(repo=repo)
    assert service.get_item(42) is None
