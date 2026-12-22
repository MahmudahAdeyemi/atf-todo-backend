"""Database tables: users -> lists -> items.

Importing them here registers every table with Base.metadata,
which Alembic and the tests rely on.
"""

from app.models.item import Item
from app.models.todo_list import TodoList
from app.models.user import User

__all__ = ["Item", "TodoList", "User"]
