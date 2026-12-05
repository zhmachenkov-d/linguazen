from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok() -> None:
    # Lifespan runs only under `with TestClient(...)`; plain construction skips migrate.
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}