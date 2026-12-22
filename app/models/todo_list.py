from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IdTimestampMixin

if TYPE_CHECKING:
    from app.models.item import Item
    from app.models.user import User


class TodoList(IdTimestampMixin, Base):
    __tablename__ = "lists"

    name: Mapped[str] = mapped_column(String(100))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    owner: Mapped["User"] = relationship(back_populates="lists")
    items: Mapped[list["Item"]] = relationship(
        back_populates="todo_list",
        cascade="all, delete-orphan",
        passive_deletes=True,
        # Open items first, then done items; oldest first inside each group.
        order_by="(Item.done, Item.created_at, Item.id)",
    )
