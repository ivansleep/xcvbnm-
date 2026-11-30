# Доменная модель заметки. Не знает ни про HTTP, ни про хранилище.
from dataclasses import dataclass


@dataclass
class Item:
    id: int
    title: str
    body: str
