from datetime import datetime

from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.common import NonEmptyText


class ItemCreate(BaseModel):
    text: NonEmptyText


class ItemUpdate(BaseModel):
    text: NonEmptyText | None = None
    done: bool | None = None

    @model_validator(mode="after")
    def at_least_one_field(self):
        if self.text is None and self.done is None:
            raise ValueError("Send 'text' or 'done' to update an item.")
        return self


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    list_id: int
    text: str
    done: bool
    created_at: datetime
