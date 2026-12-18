"""List rules."""
from ...core.config import get_settings
from . import repository


class ListError(ValueError):
    def __init__(self, code: str, message: str, status: int = 422) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _clean_name(raw: str) -> str:
    name = " ".join(str(raw or "").split())
    if not name:
        raise ListError("name_required", "A list needs a name.")
    if len(name) > get_settings().max_list_name_len:
        raise ListError("name_too_long", f"A list name is limited to {get_settings().max_list_name_len} characters.")
    return name


def create_list(user_id: int, name: str) -> dict:
    return repository.create(user_id, _clean_name(name))


def list_lists(user_id: int) -> list[dict]:
    return repository.all_for_user(user_id)


def require_list(user_id: int, list_id: int) -> dict:
    found = repository.get(user_id, list_id)
    if found is None:
        # Same answer whether it does not exist or belongs to someone else:
        # a 403 would confirm the id exists.
        raise ListError("list_not_found", "No list with that id.", status=404)
    return found


def rename_list(user_id: int, list_id: int, name: str) -> dict:
    require_list(user_id, list_id)
    return repository.rename(user_id, list_id, _clean_name(name))


def delete_list(user_id: int, list_id: int) -> None:
    require_list(user_id, list_id)
    repository.delete(user_id, list_id)
