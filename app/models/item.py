from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IdTimestampMixin

if TYPE_CHECKING:
    from app.models.todo_list import TodoList


class Item(IdTimestampMixin, Base):
    __tablename__ = "items"

    text: Mapped[str] = mapped_column(String(500))
    done: Mapped[bool] = mapped_column(Boolean, default=False)
    list_id: Mapped[int] = mapped_column(ForeignKey("lists.id", ondelete="CASCADE"), index=True)

    todo_list: Mapped["TodoList"] = relationship(back_populates="items")
