import tempfile

from app import create_app


def test_health():

    app = create_app()

    response = app.test_client().get("/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "UP"


def test_create_task():

    app = create_app()

    client = app.test_client()

    response = client.post(
        "/api/tasks",
        json={
            "title": "Learn Docker"
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["title"] == "Learn Docker"