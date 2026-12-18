"""Registration and login rules."""
import re

from ...core.config import get_settings
from ...core.security import hash_password, verify_password
from . import repository

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


class AuthError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _validate(email: str, password: str) -> tuple[str, str]:
    email = (email or "").strip().lower()
    password = password or ""
    if not EMAIL_RE.match(email):
        raise AuthError("invalid_email", "Enter a valid email address.")
    if len(password) < get_settings().min_password_len:
        raise AuthError("weak_password", f"Password must be at least {get_settings().min_password_len} characters.")
    return email, password


def register(email: str, password: str) -> dict:
    email, password = _validate(email, password)
    user = repository.create_user(email, hash_password(password))
    if user is None:
        raise AuthError("email_taken", "That email is already registered.")
    return user


def login(email: str, password: str) -> dict:
    email = (email or "").strip().lower()
    record = repository.find_by_email(email)
    # One message for both failures: never reveal whether an email exists.
    if record is None or not verify_password(password or "", record["password_hash"]):
        raise AuthError("invalid_credentials", "Email or password is incorrect.")
    return {"id": record["id"], "email": record["email"]}


def start_session(user_id: int) -> str:
    return repository.create_session(user_id, get_settings().session_days)


def end_session(token: str | None) -> None:
    if token:
        repository.delete_session(token)
