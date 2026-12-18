"""Data access for lists. Every query is scoped by user_id, so isolation is structural."""
from datetime import datetime, timezone

from ...core.db import connect


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def create(user_id: int, name: str) -> dict:
    now = _now()
    with connect() as con:
        cur = con.execute(
            "INSERT INTO list (user_id, name, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (user_id, name, now, now),
        )
        row = con.execute("SELECT * FROM list WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def all_for_user(user_id: int) -> list[dict]:
    with connect() as con:
        rows = con.execute(
            """SELECT l.*,
                      (SELECT COUNT(*) FROM task t WHERE t.list_id = l.id) AS task_count,
                      (SELECT COUNT(*) FROM task t WHERE t.list_id = l.id AND t.completed = 0) AS open_count
               FROM list l WHERE l.user_id = ?
               ORDER BY l.created_at ASC, l.id ASC""",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get(user_id: int, list_id: int) -> dict | None:
    with connect() as con:
        row = con.execute(
            "SELECT * FROM list WHERE id = ? AND user_id = ?", (list_id, user_id)
        ).fetchone()
    return dict(row) if row else None


def rename(user_id: int, list_id: int, name: str) -> dict | None:
    with connect() as con:
        con.execute(
            "UPDATE list SET name = ?, updated_at = ? WHERE id = ? AND user_id = ?",
            (name, _now(), list_id, user_id),
        )
        row = con.execute("SELECT * FROM list WHERE id = ? AND user_id = ?", (list_id, user_id)).fetchone()
    return dict(row) if row else None


def delete(user_id: int, list_id: int) -> bool:
    with connect() as con:
        cur = con.execute("DELETE FROM list WHERE id = ? AND user_id = ?", (list_id, user_id))
    return cur.rowcount > 0
