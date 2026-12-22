from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import NonEmptyName
from app.schemas.item import ItemOut


class ListCreate(BaseModel):
    name: NonEmptyName


class ListUpdate(BaseModel):
    name: NonEmptyName


class ListSummary(BaseModel):
    """Used in GET /lists: no items, just the counts."""

    id: int
    name: str
    open_count: int
    total_count: int
    created_at: datetime


class ListDetail(ListSummary):
    """Used in GET /lists/{id}: includes the items."""

    items: list[ItemOut]
