"""Request dependencies: the one place a cookie becomes a user."""
from fastapi import Depends, HTTPException, Request

from .config import get_settings
from .db import connect


def current_user(request: Request):
    """Return the signed-in user, or raise 401."""
    session = request.cookies.get(get_settings().session_cookie)
    if not session:
        raise HTTPException(401, detail={"error": {"code": "not_signed_in", "message": "Sign in to continue."}})
    with connect() as con:
        row = con.execute(
            """SELECT u.id, u.email FROM session s JOIN user u ON u.id = s.user_id
               WHERE s.token = ? AND s.expires_at > datetime('now')""",
            (session,),
        ).fetchone()
    if row is None:
        raise HTTPException(401, detail={"error": {"code": "session_expired", "message": "Your session has ended. Sign in again."}})
    return {"id": row["id"], "email": row["email"]}


RequireUser = Depends(current_user)
