# Pydantic-схемы транспорта. Только валидация, без логики.
from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    title: str = Field(min_length=1)
    body: str = ""


class ItemResponse(BaseModel):
    id: int
    title: str
    body: str
