"""Lists. Every query is limited to the given user's own lists."""

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.models import Item, TodoList, User
from app.schemas import ItemOut, ListDetail, ListSummary

LIST_NOT_FOUND = "List not found."


def get_owned_list(db: Session, user: User, list_id: int, with_items: bool = False) -> TodoList:
    """The ownership check. Missing and someone-else's look the same: 404."""
    query = select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user.id)
    if with_items:
        query = query.options(selectinload(TodoList.items))
    todo_list = db.scalar(query)
    if todo_list is None:
        raise NotFoundError(LIST_NOT_FOUND)
    return todo_list


def to_detail(todo_list: TodoList) -> ListDetail:
    items = [ItemOut.model_validate(i) for i in todo_list.items]
    return ListDetail(
        id=todo_list.id,
        name=todo_list.name,
        created_at=todo_list.created_at,
        open_count=sum(1 for i in items if not i.done),
        total_count=len(items),
        items=items,
    )


def list_summaries(db: Session, user: User) -> list[ListSummary]:
    # Count open and total items in the database, in one query.
    open_count = func.coalesce(func.sum(case((Item.done.is_(False), 1), else_=0)), 0)
    rows = db.execute(
        select(TodoList, open_count, func.count(Item.id))
        .outerjoin(Item, Item.list_id == TodoList.id)
        .where(TodoList.user_id == user.id)
        .group_by(TodoList.id)
        .order_by(TodoList.created_at, TodoList.id)
    ).all()
    return [
        ListSummary(
            id=lst.id,
            name=lst.name,
            created_at=lst.created_at,
            open_count=int(open_n),
            total_count=int(total_n),
        )
        for lst, open_n, total_n in rows
    ]


def get_list(db: Session, user: User, list_id: int) -> ListDetail:
    return to_detail(get_owned_list(db, user, list_id, with_items=True))


def create_list(db: Session, user: User, name: str) -> ListDetail:
    todo_list = TodoList(name=name, user_id=user.id, items=[])
    db.add(todo_list)
    db.commit()
    return to_detail(todo_list)


def rename_list(db: Session, user: User, list_id: int, name: str) -> ListDetail:
    todo_list = get_owned_list(db, user, list_id, with_items=True)
    todo_list.name = name
    db.commit()
    return to_detail(todo_list)


def delete_list(db: Session, user: User, list_id: int) -> None:
    todo_list = get_owned_list(db, user, list_id)
    db.delete(todo_list)  # its items are deleted with it
    db.commit()
