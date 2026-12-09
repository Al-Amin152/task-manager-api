
import pytest
import main

from fastapi.testclient import TestClient

client = TestClient(main.app)


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    test_db = tmp_path / "test_tasks.db"

    monkeypatch.setattr(main, "DATABASE", test_db)

    main.init_db()

    return test_db


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task(test_database):
    response = client.post(
        "/tasks",
        json={
            "title": "Test Python",
            "priority": "high",
            "status": "todo"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Test Python"
    assert data["priority"] == "high"
    assert data["status"] == "todo"

def test_get_tasks(test_database):
    client.post(
        "/tasks",
        json={
            "title": "Learn FastAPI",
            "priority": "high",
            "status": "todo"
        }
    )

    response = client.get("/tasks")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Learn FastAPI"


def test_duplicate_task(test_database):
    task_data = {
        "title": "Learn Python",
        "priority": "high",
        "status": "todo"
    }

    first_response = client.post("/tasks", json=task_data)
    second_response = client.post("/tasks", json=task_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409

def test_get_task_by_id(test_database):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Practice Python",
            "priority": "medium",
            "status": "todo"
        }
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Practice Python"


def test_get_nonexistent_task(test_database):
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_update_task(test_database):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Old Task",
            "priority": "low",
            "status": "todo"
        }
    )

    task_id = create_response.json()["id"]

    update_response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Updated Task",
            "priority": "high",
            "status": "done"
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated Task"
    assert update_response.json()["priority"] == "high"
    assert update_response.json()["status"] == "done"


def test_delete_task(test_database):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Task to Delete",
            "priority": "medium",
            "status": "todo"
        }
    )

    task_id = create_response.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}")

    assert delete_response.status_code == 200

    get_response = client.get(f"/tasks/{task_id}")

    assert get_response.status_code == 404

def test_invalid_task_data(test_database):
    response = client.post(
        "/tasks",
        json={
            "title": "",
            "priority": "urgent",
            "status": "pending"
        }
    )

    assert response.status_code == 422


def test_filter_tasks_by_status(test_database):
    client.post(
        "/tasks",
        json={
            "title": "Pending Task",
            "priority": "high",
            "status": "todo"
        }
    )

    client.post(
        "/tasks",
        json={
            "title": "Completed Task",
            "priority": "low",
            "status": "done"
        }
    )

    response = client.get("/tasks?status=todo")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["title"] == "Pending Task"


def test_filter_tasks_by_priority(test_database):
    client.post(
        "/tasks",
        json={
            "title": "High Priority Task",
            "priority": "high",
            "status": "todo"
        }
    )

    client.post(
        "/tasks",
        json={
            "title": "Low Priority Task",
            "priority": "low",
            "status": "todo"
        }
    )

    response = client.get("/tasks?priority=high")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["title"] == "High Priority Task"

def test_task_pagination(test_database):
    for i in range(1, 4):
        client.post(
            "/tasks",
            json={
                "title": f"Task {i}",
                "priority": "medium",
                "status": "todo"
            }
        )

    response = client.get("/tasks?page=1&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["limit"] == 2

    second_page = client.get("/tasks?page=2&limit=2")

    assert second_page.status_code == 200
    assert len(second_page.json()["items"]) == 1


def test_task_statistics(test_database):
    client.post(
        "/tasks",
        json={
            "title": "Pending Task",
            "priority": "low",
            "status": "todo"
        }
    )

    client.post(
        "/tasks",
        json={
            "title": "Completed Task",
            "priority": "high",
            "status": "done"
        }
    )

    client.post(
        "/tasks",
        json={
            "title": "Working Task",
            "priority": "medium",
            "status": "in_progress"
        }
    )

    response = client.get("/tasks/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["total_tasks"] == 3
    assert data["completed_tasks"] == 1
    assert data["pending_tasks"] == 1
    assert data["in_progress_tasks"] == 1
