"""Data access for tasks. Ownership is checked through the parent list, never trusted from input."""
from datetime import datetime, timezone

from ...core.db import connect


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def create(list_id: int, title: str) -> dict:
    now = _now()
    with connect() as con:
        cur = con.execute(
            "INSERT INTO task (list_id, title, completed, created_at, updated_at) VALUES (?, ?, 0, ?, ?)",
            (list_id, title, now, now),
        )
        row = con.execute("SELECT * FROM task WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def all_for_list(list_id: int, filter_: str = "all") -> list[dict]:
    sql = "SELECT * FROM task WHERE list_id = ?"
    if filter_ == "active":
        sql += " AND completed = 0"
    elif filter_ == "completed":
        sql += " AND completed = 1"
    sql += " ORDER BY completed ASC, created_at ASC, id ASC"
    with connect() as con:
        return [dict(r) for r in con.execute(sql, (list_id,))]


def get_for_user(user_id: int, task_id: int) -> dict | None:
    """A task is visible only if its list belongs to this user."""
    with connect() as con:
        row = con.execute(
            """SELECT t.* FROM task t JOIN list l ON l.id = t.list_id
               WHERE t.id = ? AND l.user_id = ?""",
            (task_id, user_id),
        ).fetchone()
    return dict(row) if row else None


def update(user_id: int, task_id: int, *, title: str | None = None, completed: bool | None = None) -> dict | None:
    fields, values = [], []
    if title is not None:
        fields.append("title = ?")
        values.append(title)
    if completed is not None:
        fields.append("completed = ?")
        values.append(1 if completed else 0)
    if not fields:
        return None

    fields.append("updated_at = ?")
    values.extend([_now(), task_id, user_id])

    with connect() as con:
        con.execute(
            f"""UPDATE task SET {', '.join(fields)}
                WHERE id = ? AND EXISTS (
                    SELECT 1 FROM list
                    WHERE list.id = task.list_id AND list.user_id = ?
                )""",
            values,
        )
        row = con.execute(
            """SELECT task.* FROM task
               JOIN list ON list.id = task.list_id
               WHERE task.id = ? AND list.user_id = ?""",
            (task_id, user_id),
        ).fetchone()
    return dict(row) if row else None


def delete(user_id: int, task_id: int) -> bool:
    with connect() as con:
        cur = con.execute(
            """DELETE FROM task WHERE id = ? AND EXISTS (
                   SELECT 1 FROM list
                   WHERE list.id = task.list_id AND list.user_id = ?
               )""",
            (task_id, user_id),
        )
    return cur.rowcount > 0


def counts(list_id: int) -> dict[str, int]:
    with connect() as con:
        row = con.execute(
            """SELECT COUNT(*) AS total, SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) AS open
               FROM task WHERE list_id = ?""",
            (list_id,),
        ).fetchone()
    return {"all": row["total"] or 0, "open": row["open"] or 0}
