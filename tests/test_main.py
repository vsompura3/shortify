from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Shortify API!"}


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_info_endpoint():
    response = client.get("/api/v1/info")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Shortify API"
    assert data["version"] == "1.0.0"


def test_about_endpoint():
    response = client.get("/api/v1/about")
    assert response.status_code == 200
    data = response.json()
    assert data["author"] == "Vaibhav Sompura"
    assert "github" in data