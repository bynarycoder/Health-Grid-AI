import pytest
from fastapi.testclient import TestClient

from app.core.db import init_db
from app.main import app


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    fake = type("S", (), {
        "db_path": db,
        "session_days": 7,
        "session_cookie": "hg_session",
        "cookie_secure": False,
                          "min_password_len": 8, "max_title_len": 120, "max_list_name_len": 60})
    monkeypatch.setattr("app.core.db.get_settings", lambda: fake)
    monkeypatch.setattr("app.features.auth.repository.get_settings", lambda: fake, raising=False)
    monkeypatch.setattr("app.features.auth.router.get_settings", lambda: fake)
    monkeypatch.setattr("app.core.deps.get_settings", lambda: fake)
    init_db(db)
    yield db


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def alice(client):
    """A signed-in client. Cookies are kept in this client's jar."""
    r = client.post("/api/v1/auth/register", json={"email": "alice@example.com", "password": "correct-horse"})
    assert r.status_code == 201
    return client


@pytest.fixture
def bob():
    """A second user with their own cookie jar."""
    c = TestClient(app)
    r = c.post("/api/v1/auth/register", json={"email": "bob@example.com", "password": "another-pass"})
    assert r.status_code == 201
    return c
