from pydantic import BaseModel


class TaskOut(BaseModel):
    id: int
    listId: int
    title: str
    completed: bool
    createdAt: str
    updatedAt: str


class TasksOut(BaseModel):
    items: list[TaskOut]
    counts: dict[str, int]


class TaskCreate(BaseModel):
    title: str


class TaskUpdate(BaseModel):
    title: str | None = None
    completed: bool | None = None
