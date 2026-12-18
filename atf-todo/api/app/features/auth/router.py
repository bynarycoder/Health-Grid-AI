"""Auth endpoints. Cookies are set here and nowhere else."""
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response

from ...core.config import get_settings
from ...core.deps import current_user
from .schemas import Credentials, UserOut
from .service import AuthError, end_session, login, register, start_session

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
settings = get_settings()


def _set_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        settings.session_cookie,
        token,
        max_age=settings.session_days * 24 * 3600,
        httponly=True,          # unreadable from JavaScript: no token theft via XSS
        samesite="lax",         # blocks CSRF from other sites
        secure=False,           # set True behind HTTPS in deployment
        path="/",
    )


def _fail(exc: AuthError) -> HTTPException:
    status = {
        "invalid_credentials": 401,
        "not_signed_in": 401,
        "session_expired": 401,
        "email_taken": 409,
    }.get(exc.code, 422)
    return HTTPException(status, detail={"error": {"code": exc.code, "message": exc.message}})


@router.post("/register", response_model=UserOut, status_code=201)
def register_endpoint(body: Credentials, response: Response):
    try:
        user = register(body.email, body.password)
    except AuthError as exc:
        raise _fail(exc)
    _set_cookie(response, start_session(user["id"]))
    return user


@router.post("/login", response_model=UserOut)
def login_endpoint(body: Credentials, response: Response):
    try:
        user = login(body.email, body.password)
    except AuthError as exc:
        raise _fail(exc)
    _set_cookie(response, start_session(user["id"]))
    return user


@router.post("/logout", status_code=204)
def logout_endpoint(response: Response, hg_session: str | None = Cookie(default=None)):
    end_session(hg_session)
    response.delete_cookie(settings.session_cookie, path="/")
    return None


@router.get("/me", response_model=UserOut)
def me_endpoint(user=Depends(current_user)):
    return user
