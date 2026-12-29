from datetime import date, timedelta

import pytest

from app import create_app, db


@pytest.fixture()
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.sqlite3'}",
            "SECRET_KEY": "test-key-not-for-production",
        }
    )
    with app.test_client() as test_client:
        yield test_client
    with app.app_context():
        db.session.remove()
        db.drop_all()


def register(client, email="alex@example.com"):
    return client.post(
        "/api/auth/register",
        json={"username": "Alex", "email": email, "password": "a-very-long-test-password"},
    )


def task_payload(**overrides):
    payload = {
        "title": "Finish the lab report",
        "description": "Write up the results.",
        "category": "Assignment",
        "priority": "High",
        "importance": 4,
        "due_date": "",
        "estimated_hours": 3,
        "status": "Pending",
    }
    payload.update(overrides)
    return payload


def test_empty_account_has_no_tasks_and_zero_progress(client):
    assert register(client).status_code == 201
    assert client.get("/api/tasks").json["tasks"] == []
    summary = client.get("/api/summary").json
    assert summary["total"] == 0
    assert summary["overdue"] == 0
    assert summary["counts"]["Completed"] == 0


def test_duplicate_titles_are_rejected_without_case_sensitivity(client):
    register(client)
    assert client.post("/api/tasks", json=task_payload()).status_code == 201
    duplicate = client.post("/api/tasks", json=task_payload(title="  FINISH THE LAB REPORT "))
    assert duplicate.status_code == 409
    assert "already have" in duplicate.json["error"]


@pytest.mark.parametrize(
    "changes",
    [
        {"priority": "Urgent"},
        {"status": "Blocked"},
        {"importance": 6},
        {"due_date": "not-a-date"},
        {"estimated_hours": 0},
    ],
)
def test_invalid_task_values_are_rejected(client, changes):
    register(client)
    response = client.post("/api/tasks", json=task_payload(**changes))
    assert response.status_code == 400
    assert response.json["error"]


def test_deadline_filter_separates_overdue_and_upcoming_tasks(client):
    register(client)
    client.post("/api/tasks", json=task_payload(title="Overdue task", due_date="2000-01-01"))
    client.post("/api/tasks", json=task_payload(title="No deadline task", due_date="", priority="Low"))
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    client.post("/api/tasks", json=task_payload(title="Upcoming task", due_date=tomorrow))
    overdue = client.get("/api/tasks?due=overdue").json["tasks"]
    upcoming = client.get("/api/tasks?due=upcoming").json["tasks"]
    assert [task["title"] for task in overdue] == ["Overdue task"]
    assert overdue[0]["recommendation"]["priority"] in ("High", "Critical")
    assert [task["title"] for task in upcoming] == ["Upcoming task"]


def test_authentication_requires_csrf_token(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'csrf.sqlite3'}",
            "SECRET_KEY": "test-key-not-for-production",
        }
    )
    with app.test_client() as csrf_client:
        response = csrf_client.post(
            "/api/auth/register",
            json={
                "username": "Alex",
                "email": "alex@example.com",
                "password": "a-very-long-test-password",
            },
        )
        assert response.status_code == 400
    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_tasks_are_private_to_their_owner(client):
    register(client)
    created = client.post("/api/tasks", json=task_payload()).json["task"]
    client.post("/api/auth/logout")
    register(client, email="sam@example.com")
    assert client.get("/api/tasks").json["tasks"] == []
    assert client.delete(f"/api/tasks/{created['id']}").status_code == 404


def test_task_status_can_be_completed_and_updates_summary(client):
    register(client)
    created = client.post("/api/tasks", json=task_payload()).json["task"]
    response = client.patch(f"/api/tasks/{created['id']}", json={"status": "Completed"})
    assert response.status_code == 200
    assert response.json["task"]["status"] == "Completed"
    assert client.get("/api/summary").json["counts"]["Completed"] == 1
