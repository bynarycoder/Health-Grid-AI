"""Task rules. Ownership is resolved before anything is changed."""
from ...core.config import get_settings
from ..lists.service import ListError, require_list
from . import repository

VALID_FILTERS = {"all", "active", "completed"}


class TaskError(ValueError):
    def __init__(self, code: str, message: str, status: int = 422) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _clean_title(raw: str) -> str:
    title = " ".join(str(raw or "").split())
    if not title:
        raise TaskError("title_required", "A task needs a title.")
    if len(title) > get_settings().max_title_len:
        raise TaskError("title_too_long", f"A task title is limited to {get_settings().max_title_len} characters.")
    return title


def _require_task(user_id: int, task_id: int) -> dict:
    task = repository.get_for_user(user_id, task_id)
    if task is None:
        raise TaskError("task_not_found", "No task with that id.", status=404)
    return task


def add_task(user_id: int, list_id: int, title: str) -> dict:
    require_list(user_id, list_id)          # raises 404 if the list is not theirs
    return repository.create(list_id, _clean_title(title))


def list_tasks(user_id: int, list_id: int, filter_: str = "all") -> tuple[list[dict], dict]:
    require_list(user_id, list_id)
    if filter_ not in VALID_FILTERS:
        raise TaskError("invalid_filter", "filter must be one of: all, active, completed.")
    return repository.all_for_list(list_id, filter_), repository.counts(list_id)


def edit_task(user_id: int, task_id: int, *, title: str | None = None, completed: bool | None = None) -> dict:
    _require_task(user_id, task_id)
    if title is None and completed is None:
        raise TaskError("nothing_to_update", "Send a title or a completed value.")
    clean = _clean_title(title) if title is not None else None
    updated = repository.update(user_id, task_id, title=clean, completed=completed)
    if updated is None:
        raise TaskError("task_not_found", "No task with that id.", status=404)
    return updated


def remove_task(user_id: int, task_id: int) -> None:
    _require_task(user_id, task_id)
    if not repository.delete(user_id, task_id):
        raise TaskError("task_not_found", "No task with that id.", status=404)
