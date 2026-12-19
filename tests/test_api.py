import pytest

from backend.app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite")})
    return app.test_client()


def test_list_tasks_starts_empty(client):
    response = client.get("/api/tasks")
    assert response.status_code == 200
    assert response.get_json() == {"tasks": []}


def test_cors_is_limited_to_local_frontend(client):
    allowed = client.get(
        "/api/tasks", headers={"Origin": "http://127.0.0.1:8000"}
    )
    denied = client.get(
        "/api/tasks", headers={"Origin": "https://example.com"}
    )
    assert allowed.headers["Access-Control-Allow-Origin"] == "http://127.0.0.1:8000"
    assert "Access-Control-Allow-Origin" not in denied.headers


def test_create_and_retrieve_task(client):
    created = client.post(
        "/api/tasks",
        json={"title": "Write tests", "description": "Cover the task API"},
    )
    assert created.status_code == 201
    task = created.get_json()["task"]
    assert task["title"] == "Write tests"
    assert task["description"] == "Cover the task API"
    assert task["status"] == "pending"
    assert task["id"] > 0
    assert task["created_at"]

    retrieved = client.get("/api/tasks")
    assert retrieved.status_code == 200
    assert retrieved.get_json()["tasks"] == [task]


def test_tasks_are_returned_newest_first(client):
    first = client.post("/api/tasks", json={"title": "First"}).get_json()["task"]
    second = client.post("/api/tasks", json={"title": "Second"}).get_json()["task"]

    response = client.get("/api/tasks")
    assert response.status_code == 200
    assert [task["id"] for task in response.get_json()["tasks"]] == [
        second["id"],
        first["id"],
    ]


def test_create_task_with_invalid_input(client):
    for payload in (
        {},
        {"title": "  "},
        {"title": 42},
        {"title": "Valid", "status": "blocked"},
        {"title": "Valid", "status": []},
    ):
        response = client.post("/api/tasks", json=payload)
        assert response.status_code == 400
        assert "error" in response.get_json()


def test_update_task(client):
    task_id = client.post("/api/tasks", json={"title": "Draft"}).get_json()["task"]["id"]
    response = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "Final draft", "status": "completed"},
    )
    assert response.status_code == 200
    updated = response.get_json()["task"]
    assert updated["title"] == "Final draft"
    assert updated["status"] == "completed"
    assert updated["description"] == ""


def test_update_rejects_invalid_fields(client):
    task_id = client.post("/api/tasks", json={"title": "Draft"}).get_json()["task"]["id"]
    for payload in ({}, {"status": "unknown"}, {"priority": "high"}):
        response = client.put(f"/api/tasks/{task_id}", json=payload)
        assert response.status_code == 400


def test_missing_task_ids_return_404(client):
    assert client.put("/api/tasks/999", json={"status": "completed"}).status_code == 404
    assert client.delete("/api/tasks/999").status_code == 404


def test_delete_task(client):
    task_id = client.post("/api/tasks", json={"title": "Remove me"}).get_json()["task"]["id"]
    response = client.delete(f"/api/tasks/{task_id}")
    assert response.status_code == 204
    assert client.get("/api/tasks").get_json()["tasks"] == []


def test_malformed_json_is_rejected(client):
    response = client.post(
        "/api/tasks", data="{", content_type="application/json"
    )
    assert response.status_code == 400

