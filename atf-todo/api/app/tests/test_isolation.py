"""The requirement ATF will test: one user cannot reach another user's data."""

from app.features.tasks import repository as task_repository


def _setup_alice(alice):
    lst = alice.post("/api/v1/lists", json={"name": "Alice private"}).json()
    task = alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "Alice task"}).json()
    return lst, task


def test_bob_cannot_see_alices_lists(alice, bob):
    _setup_alice(alice)
    assert bob.get("/api/v1/lists").json()["items"] == []


def test_bob_cannot_read_alices_list(alice, bob):
    lst, _ = _setup_alice(alice)
    assert bob.get(f"/api/v1/lists/{lst['id']}").status_code == 404


def test_bob_cannot_read_alices_tasks(alice, bob):
    lst, _ = _setup_alice(alice)
    assert bob.get(f"/api/v1/lists/{lst['id']}/tasks").status_code == 404


def test_bob_cannot_add_a_task_to_alices_list(alice, bob):
    lst, _ = _setup_alice(alice)
    r = bob.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "Injected"})
    assert r.status_code == 404
    assert alice.get(f"/api/v1/lists/{lst['id']}/tasks").json()["counts"]["all"] == 1


def test_bob_cannot_edit_or_delete_alices_task(alice, bob):
    _, task = _setup_alice(alice)
    assert bob.patch(f"/api/v1/tasks/{task['id']}", json={"completed": True}).status_code == 404
    assert bob.delete(f"/api/v1/tasks/{task['id']}").status_code == 404
    still_there = alice.get("/api/v1/lists").json()["items"][0]
    assert still_there["taskCount"] == 1


def test_bob_cannot_rename_or_delete_alices_list(alice, bob):
    lst, _ = _setup_alice(alice)
    assert bob.patch(f"/api/v1/lists/{lst['id']}", json={"name": "Hijacked"}).status_code == 404
    assert bob.delete(f"/api/v1/lists/{lst['id']}").status_code == 404
    assert alice.get(f"/api/v1/lists/{lst['id']}").json()["name"] == "Alice private"


def test_signed_out_requests_are_rejected_for_every_private_route(alice):
    lst, task = _setup_alice(alice)
    alice.cookies.clear()
    for method, path in [("get", "/api/v1/lists"), ("get", f"/api/v1/lists/{lst['id']}"),
                         ("get", f"/api/v1/lists/{lst['id']}/tasks"),
                         ("post", "/api/v1/lists"), ("patch", f"/api/v1/tasks/{task['id']}"),
                         ("delete", f"/api/v1/tasks/{task['id']}")]:
        r = getattr(alice, method)(path, **({"json": {"name": "x"}} if method in {"post", "patch"} else {}))
        assert r.status_code == 401, f"{method} {path} returned {r.status_code}"

def test_repository_rejects_cross_user_task_update(alice, bob):
    lst, task = _setup_alice(alice)
    bob_id = bob.get("/api/v1/auth/me").json()["id"]

    result = task_repository.update(bob_id, task["id"], completed=True)

    assert result is None
    tasks = alice.get(f"/api/v1/lists/{lst['id']}/tasks").json()["items"]
    assert tasks[0]["completed"] is False


def test_repository_rejects_cross_user_task_delete(alice, bob):
    lst, task = _setup_alice(alice)
    bob_id = bob.get("/api/v1/auth/me").json()["id"]

    result = task_repository.delete(bob_id, task["id"])

    assert result is False
    tasks = alice.get(f"/api/v1/lists/{lst['id']}/tasks").json()["items"]
    assert len(tasks) == 1
    assert tasks[0]["id"] == task["id"]
