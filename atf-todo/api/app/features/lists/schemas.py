from pydantic import BaseModel


class ListCreate(BaseModel):
    name: str


class ListRename(BaseModel):
    name: str


class ListOut(BaseModel):
    id: int
    name: str
    taskCount: int = 0
    openCount: int = 0


class ListsOut(BaseModel):
    items: list[ListOut]
