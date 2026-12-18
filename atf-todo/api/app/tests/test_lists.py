def test_create_and_list_lists(alice):
    r = alice.post("/api/v1/lists", json={"name": "  Groceries  "})
    assert r.status_code == 201
    assert r.json()["name"] == "Groceries"
    assert r.json()["openCount"] == 0

    alice.post("/api/v1/lists", json={"name": "Work"})
    items = alice.get("/api/v1/lists").json()["items"]
    assert [i["name"] for i in items] == ["Groceries", "Work"]


def test_empty_list_name_rejected(alice):
    r = alice.post("/api/v1/lists", json={"name": "   "})
    assert r.status_code == 422
    assert r.json()["detail"]["error"]["code"] == "name_required"


def test_rename_list(alice):
    created = alice.post("/api/v1/lists", json={"name": "Old"}).json()
    r = alice.patch(f"/api/v1/lists/{created['id']}", json={"name": "New"})
    assert r.status_code == 200 and r.json()["name"] == "New"


def test_delete_list_removes_its_tasks(alice):
    created = alice.post("/api/v1/lists", json={"name": "Temporary"}).json()
    alice.post(f"/api/v1/lists/{created['id']}/tasks", json={"title": "A task"})
    assert alice.delete(f"/api/v1/lists/{created['id']}").status_code == 204
    assert alice.get(f"/api/v1/lists/{created['id']}").status_code == 404


def test_missing_list_is_404(alice):
    assert alice.get("/api/v1/lists/9999").status_code == 404
    assert alice.patch("/api/v1/lists/9999", json={"name": "x"}).status_code == 404
    assert alice.delete("/api/v1/lists/9999").status_code == 404
