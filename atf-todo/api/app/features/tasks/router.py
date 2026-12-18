"""Task endpoints. Nested under a list for creation, flat for editing."""
from fastapi import APIRouter, Depends, HTTPException, Query

from ...core.deps import current_user
from ..lists.service import ListError
from .schemas import TaskCreate, TaskOut, TasksOut, TaskUpdate
from .service import TaskError, add_task, edit_task, list_tasks, remove_task

router = APIRouter(prefix="/api/v1", tags=["tasks"], dependencies=[Depends(current_user)])


def _fail(exc) -> HTTPException:
    return HTTPException(exc.status, detail={"error": {"code": exc.code, "message": exc.message}})


def _out(row) -> TaskOut:
    return TaskOut(id=row["id"], listId=row["list_id"], title=row["title"],
                   completed=bool(row["completed"]),
                   createdAt=row["created_at"], updatedAt=row["updated_at"])


@router.get("/lists/{list_id}/tasks", response_model=TasksOut)
def list_endpoint(list_id: int, filter: str = Query("all"), user=Depends(current_user)):
    try:
        items, counts = list_tasks(user["id"], list_id, filter)
    except (TaskError, ListError) as exc:
        raise _fail(exc)
    return TasksOut(items=[_out(t) for t in items], counts=counts)


@router.post("/lists/{list_id}/tasks", response_model=TaskOut, status_code=201)
def create_endpoint(list_id: int, body: TaskCreate, user=Depends(current_user)):
    try:
        return _out(add_task(user["id"], list_id, body.title))
    except (TaskError, ListError) as exc:
        raise _fail(exc)


@router.patch("/tasks/{task_id}", response_model=TaskOut)
def update_endpoint(task_id: int, body: TaskUpdate, user=Depends(current_user)):
    try:
        return _out(edit_task(user["id"], task_id, title=body.title, completed=body.completed))
    except (TaskError, ListError) as exc:
        raise _fail(exc)


@router.delete("/tasks/{task_id}", status_code=204)
def delete_endpoint(task_id: int, user=Depends(current_user)):
    try:
        remove_task(user["id"], task_id)
    except (TaskError, ListError) as exc:
        raise _fail(exc)
    return None
