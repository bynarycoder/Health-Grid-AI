"""List endpoints. Every one of them requires a session and is scoped to that user."""
from fastapi import APIRouter, Depends, HTTPException

from ...core.deps import current_user
from .schemas import ListCreate, ListOut, ListRename, ListsOut
from .service import ListError, create_list, delete_list, list_lists, rename_list, require_list

router = APIRouter(prefix="/api/v1/lists", tags=["lists"], dependencies=[Depends(current_user)])


def _fail(exc: ListError) -> HTTPException:
    return HTTPException(exc.status, detail={"error": {"code": exc.code, "message": exc.message}})


def _out(row) -> ListOut:
    return ListOut(id=row["id"], name=row["name"],
                   taskCount=row.get("task_count", 0), openCount=row.get("open_count", 0))


@router.get("", response_model=ListsOut)
def list_endpoint(user=Depends(current_user)):
    return ListsOut(items=[_out(r) for r in list_lists(user["id"])])


@router.post("", response_model=ListOut, status_code=201)
def create_endpoint(body: ListCreate, user=Depends(current_user)):
    try:
        return _out(create_list(user["id"], body.name))
    except ListError as exc:
        raise _fail(exc)


@router.get("/{list_id}", response_model=ListOut)
def get_endpoint(list_id: int, user=Depends(current_user)):
    try:
        return _out(require_list(user["id"], list_id))
    except ListError as exc:
        raise _fail(exc)


@router.patch("/{list_id}", response_model=ListOut)
def rename_endpoint(list_id: int, body: ListRename, user=Depends(current_user)):
    try:
        return _out(rename_list(user["id"], list_id, body.name))
    except ListError as exc:
        raise _fail(exc)


@router.delete("/{list_id}", status_code=204)
def delete_endpoint(list_id: int, user=Depends(current_user)):
    try:
        delete_list(user["id"], list_id)
    except ListError as exc:
        raise _fail(exc)
    return None
