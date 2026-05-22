"""Basic smoke tests for the API. Run with: pytest tests/"""
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    """The health endpoint should always return 200 with status ok."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_dashboard_loads() -> None:
    """The root path should serve the HTML dashboard."""
    response = client.get("/")
    assert response.status_code == 200
    assert "QABot Pro" in response.text


def test_generate_tests_validation() -> None:
    """Test generation should reject malformed payloads."""
    response = client.post("/api/v1/tests/generate", json={})
    assert response.status_code == 422  # Pydantic validation
