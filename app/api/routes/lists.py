"""GET/POST /lists, GET/PATCH/DELETE /lists/{list_id}, POST /lists/{list_id}/items"""

from fastapi import APIRouter, Response, status

from app.api.deps import CurrentUser, DbSession
from app.schemas import ItemCreate, ItemOut, ListCreate, ListDetail, ListSummary, ListUpdate
from app.services import item_service, list_service

router = APIRouter(prefix="/lists", tags=["lists"])


@router.get("", response_model=list[ListSummary])
def get_my_lists(user: CurrentUser, db: DbSession):
    return list_service.list_summaries(db, user)


@router.post("", response_model=ListDetail, status_code=status.HTTP_201_CREATED)
def create_list(body: ListCreate, user: CurrentUser, db: DbSession):
    return list_service.create_list(db, user, body.name)


@router.get("/{list_id}", response_model=ListDetail)
def get_list(list_id: int, user: CurrentUser, db: DbSession):
    return list_service.get_list(db, user, list_id)


@router.patch("/{list_id}", response_model=ListDetail)
def rename_list(list_id: int, body: ListUpdate, user: CurrentUser, db: DbSession):
    return list_service.rename_list(db, user, list_id, body.name)


@router.delete("/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(list_id: int, user: CurrentUser, db: DbSession):
    list_service.delete_list(db, user, list_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{list_id}/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def add_item(list_id: int, body: ItemCreate, user: CurrentUser, db: DbSession):
    return item_service.add_item(db, user, list_id, body.text)
