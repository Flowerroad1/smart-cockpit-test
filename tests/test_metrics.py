"""Tests for Prometheus metrics endpoint."""

from fastapi.testclient import TestClient

from app.api.server import app


client = TestClient(app)


def test_metrics_returns_200() -> None:
    """Verify metrics endpoint is available."""
    response = client.get("/metrics")

    assert response.status_code == 200


def test_metrics_contains_api_request_counter() -> None:
    """Verify API request metric is exported."""
    response = client.get("/metrics")

    assert "smart_cockpit_api_requests_total" in response.text


def test_metrics_contains_ecu_count() -> None:
    """Verify ECU count metric is exported."""
    response = client.get("/metrics")

    assert "smart_cockpit_ecu_count" in response.text


def test_test_run_metric_exists_after_test_run() -> None:
    """Verify test run metric is exported after trigger."""
    run_response = client.post("/test/run")
    metrics_response = client.get("/metrics")

    assert run_response.status_code == 200
    assert "smart_cockpit_test_run_total" in metrics_response.text
