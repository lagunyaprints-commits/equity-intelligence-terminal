from fastapi.testclient import TestClient

from eit_api.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_system_info_is_explicit_about_data_status() -> None:
    response = client.get("/api/v1/system/info")
    assert response.status_code == 200
    assert response.json()["data_status"] == "not-connected"
