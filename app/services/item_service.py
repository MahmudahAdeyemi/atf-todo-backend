"""Items. An item belongs to a user through its list."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models import Item, TodoList, User
from app.services.list_service import get_owned_list

ITEM_NOT_FOUND = "Item not found."


def get_owned_item(db: Session, user: User, item_id: int) -> Item:
    """The ownership check for items: the item's list must belong to the user."""
    item = db.scalar(
        select(Item)
        .join(TodoList, Item.list_id == TodoList.id)
        .where(Item.id == item_id, TodoList.user_id == user.id)
    )
    if item is None:
        raise NotFoundError(ITEM_NOT_FOUND)
    return item


def add_item(db: Session, user: User, list_id: int, text: str) -> Item:
    todo_list = get_owned_list(db, user, list_id)
    item = Item(text=text, list_id=todo_list.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_item(db: Session, user: User, item_id: int, text: str | None, done: bool | None) -> Item:
    item = get_owned_item(db, user, item_id)
    if text is not None:
        item.text = text
    if done is not None:
        item.done = done
    db.commit()
    db.refresh(item)
    return item


def delete_item(db: Session, user: User, item_id: int) -> None:
    item = get_owned_item(db, user, item_id)
    db.delete(item)
    db.commit()
