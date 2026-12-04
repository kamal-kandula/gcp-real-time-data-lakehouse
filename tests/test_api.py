from fastapi.testclient import TestClient
from gcp_real_time_data_lakehouse.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint_returns_domain_result():
    response = client.post("/analyze", json={"records": [{"event_id":"evt-1","event_time":"2026-12-01T10:00:00Z","event_type":"order"},{"event_id":"evt-2","event_time":"2026-12-01T11:00:00Z","event_type":"payment"}]})
    assert response.status_code == 200
    assert "result" in response.json()


def test_invalid_payload_returns_422():
    response = client.post("/analyze", json={"records": "not-a-list"})
    assert response.status_code == 422
