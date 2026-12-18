def test_add_and_count_tasks(alice):
    lst = alice.post("/api/v1/lists", json={"name": "Today"}).json()
    r = alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "  Buy   fuel "})
    assert r.status_code == 201
    assert r.json()["title"] == "Buy fuel"
    assert r.json()["completed"] is False

    alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "Call Adam"})
    body = alice.get(f"/api/v1/lists/{lst['id']}/tasks").json()
    assert body["counts"] == {"all": 2, "open": 2}

    # the dashboard shows outstanding tasks per list
    dashboard = alice.get("/api/v1/lists").json()["items"][0]
    assert dashboard["openCount"] == 2 and dashboard["taskCount"] == 2


def test_complete_then_incomplete(alice):
    lst = alice.post("/api/v1/lists", json={"name": "L"}).json()
    task = alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "Task"}).json()

    done = alice.patch(f"/api/v1/tasks/{task['id']}", json={"completed": True}).json()
    assert done["completed"] is True
    assert alice.get(f"/api/v1/lists/{lst['id']}/tasks").json()["counts"]["open"] == 0

    undone = alice.patch(f"/api/v1/tasks/{task['id']}", json={"completed": False}).json()
    assert undone["completed"] is False
    assert alice.get(f"/api/v1/lists/{lst['id']}/tasks").json()["counts"]["open"] == 1


def test_edit_and_delete_task(alice):
    lst = alice.post("/api/v1/lists", json={"name": "L"}).json()
    task = alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "Old title"}).json()

    assert alice.patch(f"/api/v1/tasks/{task['id']}", json={"title": "New title"}).json()["title"] == "New title"
    assert alice.delete(f"/api/v1/tasks/{task['id']}").status_code == 204
    assert alice.delete(f"/api/v1/tasks/{task['id']}").status_code == 404


def test_filters(alice):
    lst = alice.post("/api/v1/lists", json={"name": "L"}).json()
    a = alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "A"}).json()
    alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "B"})
    alice.patch(f"/api/v1/tasks/{a['id']}", json={"completed": True})

    active = alice.get(f"/api/v1/lists/{lst['id']}/tasks?filter=active").json()
    completed = alice.get(f"/api/v1/lists/{lst['id']}/tasks?filter=completed").json()
    assert [t["title"] for t in active["items"]] == ["B"]
    assert [t["title"] for t in completed["items"]] == ["A"]
    assert alice.get(f"/api/v1/lists/{lst['id']}/tasks?filter=bad").status_code == 422


def test_empty_title_rejected(alice):
    lst = alice.post("/api/v1/lists", json={"name": "L"}).json()
    r = alice.post(f"/api/v1/lists/{lst['id']}/tasks", json={"title": "  "})
    assert r.status_code == 422
    assert r.json()["detail"]["error"]["code"] == "title_required"
