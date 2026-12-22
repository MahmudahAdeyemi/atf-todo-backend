from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IdTimestampMixin

if TYPE_CHECKING:
    from app.models.todo_list import TodoList


class User(IdTimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))

    lists: Mapped[list["TodoList"]] = relationship(
        back_populates="owner", cascade="all, delete-orphan", passive_deletes=True
    )
