from fastapi.testclient import TestClient


def test_register_signs_the_user_in(client):
    r = client.post("/api/v1/auth/register", json={"email": "new@example.com", "password": "longenough"})
    assert r.status_code == 201
    assert r.json()["email"] == "new@example.com"
    assert "hg_session" in r.cookies
    assert client.get("/api/v1/auth/me").json()["email"] == "new@example.com"


def test_duplicate_email_rejected(client):
    payload = {"email": "dup@example.com", "password": "longenough"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    r = TestClient(client.app).post("/api/v1/auth/register", json=payload)
    assert r.status_code == 409
    assert r.json()["detail"]["error"]["code"] == "email_taken"


def test_weak_password_rejected(client):
    r = client.post("/api/v1/auth/register", json={"email": "weak@example.com", "password": "short"})
    assert r.status_code == 422
    assert r.json()["detail"]["error"]["code"] == "weak_password"


def test_invalid_email_rejected(client):
    r = client.post("/api/v1/auth/register", json={"email": "not-an-email", "password": "longenough"})
    assert r.status_code == 422
    assert r.json()["detail"]["error"]["code"] == "invalid_email"


def test_wrong_password_and_unknown_email_give_the_same_answer(client):
    client.post("/api/v1/auth/register", json={"email": "real@example.com", "password": "longenough"})
    a = TestClient(client.app).post("/api/v1/auth/login", json={"email": "real@example.com", "password": "wrongpass"})
    b = TestClient(client.app).post("/api/v1/auth/login", json={"email": "ghost@example.com", "password": "wrongpass"})
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_private_routes_require_a_session(client):
    client.cookies.clear()
    assert client.get("/api/v1/lists").status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401


def test_logout_ends_the_session(alice):
    assert alice.get("/api/v1/auth/me").status_code == 200
    assert alice.post("/api/v1/auth/logout").status_code == 204
    assert alice.get("/api/v1/auth/me").status_code == 401


def test_password_is_hashed_not_stored(alice, fresh_db):
    import sqlite3
    con = sqlite3.connect(fresh_db)
    stored = con.execute("SELECT password_hash FROM user WHERE email = 'alice@example.com'").fetchone()[0]
    con.close()
    assert "correct-horse" not in stored
    assert stored.startswith("pbkdf2_sha256$")
    assert len(stored.split("$")[3]) == 64


def test_session_cookie_has_expected_local_security_flags(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "cookie@example.com", "password": "longenough"},
    )
    assert r.status_code == 201
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert "secure" not in cookie


def test_secure_cookie_setting_is_applied(client, monkeypatch):
    from types import SimpleNamespace
    from app.features.auth import router as auth_router

    settings = SimpleNamespace(
        session_cookie="hg_session", session_days=7, cookie_secure=True
    )
    monkeypatch.setattr(auth_router, "get_settings", lambda: settings)
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "secure@example.com", "password": "longenough"},
    )
    assert r.status_code == 201
    assert "secure" in r.headers["set-cookie"].lower()


def test_configured_cookie_name_is_used_for_full_session(client, monkeypatch):
    from types import SimpleNamespace
    from app.features.auth import router as auth_router
    from app.core import deps

    settings = SimpleNamespace(
        session_cookie="custom_session", session_days=7, cookie_secure=False
    )
    monkeypatch.setattr(auth_router, "get_settings", lambda: settings)
    monkeypatch.setattr(deps, "get_settings", lambda: settings)

    r = client.post(
        "/api/v1/auth/register",
        json={"email": "custom@example.com", "password": "longenough"},
    )
    assert r.status_code == 201
    assert "custom_session" in r.cookies
    assert client.get("/api/v1/auth/me").status_code == 200
    assert client.post("/api/v1/auth/logout").status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401


def test_cookie_secure_reads_environment(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setenv("COOKIE_SECURE", "true")
    assert Settings().cookie_secure is True
    monkeypatch.setenv("COOKIE_SECURE", "false")
    assert Settings().cookie_secure is False
