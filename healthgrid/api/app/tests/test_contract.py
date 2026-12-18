"""Contract tests. These hold even before the database is wired: they protect the rules."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_empty_list_still_carries_attribution():
    r = client.get("/api/v1/facilities")
    assert r.status_code == 200
    body = r.json()
    assert body["items"] == []
    assert any("GRID3" in a for a in body["attribution"])


def test_coordinates_must_come_in_pairs():
    assert client.get("/api/v1/facilities?lat=9.2").status_code == 422


def test_coordinates_must_be_inside_nigeria():
    r = client.get("/api/v1/facilities?lat=51.5&lng=-0.1")
    assert r.status_code == 422
    assert r.json()["detail"]["error"]["code"] == "invalid_coordinates"


def test_limit_is_bounded():
    assert client.get("/api/v1/facilities?limit=500").status_code == 422


def test_unknown_facility_is_404():
    r = client.get("/api/v1/facilities/does-not-exist")
    assert r.status_code == 404
    assert r.json()["detail"]["error"]["code"] == "unknown_facility"


def test_assistant_refuses_clinical_questions():
    r = client.get("/api/v1/assistant/ask?q=how many tablets of antibiotic should i take")
    body = r.json()
    assert body["provider"] == "template"
    assert "cannot answer medical questions" in body["answer"]


def test_assistant_says_not_recorded_rather_than_guessing():
    body = client.get("/api/v1/assistant/ask?q=nearest clinic").json()
    assert body["notRecorded"] is True
