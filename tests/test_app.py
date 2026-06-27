from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_import_and_query():
    response = client.post(
        "/assets/import",
        json=[
            {
                "id": "a1",
                "type": "domain",
                "value": "example.com",
                "status": "active",
                "source": "scan",
                "tags": ["root"],
                "metadata": {},
            }
        ],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["created"] == 1
    assert data["updated"] == 0

    response = client.get("/assets")
    assert response.status_code == 200
    assert response.json()["total"] == 1

    response = client.get("/assets/a1")
    assert response.status_code == 200
    assert response.json()["id"] == "a1"
