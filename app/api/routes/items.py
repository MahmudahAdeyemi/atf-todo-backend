"""PATCH /items/{item_id}, DELETE /items/{item_id}"""

from fastapi import APIRouter, Response, status

from app.api.deps import CurrentUser, DbSession
from app.schemas import ItemOut, ItemUpdate
from app.services import item_service

router = APIRouter(prefix="/items", tags=["items"])


@router.patch("/{item_id}", response_model=ItemOut)
def update_item(item_id: int, body: ItemUpdate, user: CurrentUser, db: DbSession):
    return item_service.update_item(db, user, item_id, body.text, body.done)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, user: CurrentUser, db: DbSession):
    item_service.delete_item(db, user, item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
