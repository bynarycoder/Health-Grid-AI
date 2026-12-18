"""Data access for users and sessions. All SQL for auth lives here."""
import sqlite3
from datetime import datetime, timedelta, timezone

from ...core.db import connect
from ...core.security import new_token


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


def create_user(email: str, password_hash: str) -> dict | None:
    now = _iso(_now())
    with connect() as con:
        try:
            cur = con.execute(
                "INSERT INTO user (email, password_hash, created_at) VALUES (?, ?, ?)",
                (email, password_hash, now),
            )
        except sqlite3.IntegrityError:
            # Only the unique-email violation is expected here. Anything else is a real
            # fault and must surface, not be reported to the user as "email taken".
            return None
        row = con.execute("SELECT id, email FROM user WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"id": row["id"], "email": row["email"]}


def find_by_email(email: str) -> dict | None:
    with connect() as con:
        row = con.execute("SELECT id, email, password_hash FROM user WHERE email = ?", (email,)).fetchone()
    return dict(row) if row else None


def create_session(user_id: int, days: int) -> str:
    token = new_token()
    now = _now()
    with connect() as con:
        con.execute(
            "INSERT INTO session (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token, user_id, _iso(now), _iso(now + timedelta(days=days))),
        )
    return token


def delete_session(token: str) -> None:
    with connect() as con:
        con.execute("DELETE FROM session WHERE token = ?", (token,))


def purge_expired() -> int:
    with connect() as con:
        cur = con.execute("DELETE FROM session WHERE expires_at <= datetime('now')")
    return cur.rowcount
