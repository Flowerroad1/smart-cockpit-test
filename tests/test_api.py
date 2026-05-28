"""Tests for FastAPI REST API."""

from fastapi.testclient import TestClient

from app.api.server import app


client = TestClient(app)


def test_health() -> None:
    """Verify health endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "smart-cockpit-test"}


def test_ecu_status() -> None:
    """Verify ECU status endpoint."""
    response = client.get("/ecu/status")
    body = response.json()

    assert response.status_code == 200
    assert body["running"] is False
    assert set(body["ecus"].keys()) == {"DoorECU", "ACECU", "AudioECU"}


def test_ecu_signal() -> None:
    """Verify ECU signal update endpoint."""
    response = client.post(
        "/ecu/signal",
        json={"ecu_name": "DoorECU", "signal_name": "DoorOpen", "value": 1},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ok"

    status = client.get("/ecu/status").json()
    assert status["ecus"]["DoorECU"]["signals"]["DoorOpen"] == 1


def test_ecu_fault() -> None:
    """Verify ECU fault injection endpoint."""
    response = client.post(
        "/ecu/fault",
        json={"ecu_name": "DoorECU", "fault_type": "timeout"},
    )

    assert response.status_code == 200
    assert response.json()["fault_type"] == "timeout"

    status = client.get("/ecu/status").json()
    assert status["ecus"]["DoorECU"]["fault"] == "timeout"


def test_ecu_fault_clear() -> None:
    """Verify ECU fault clear endpoint."""
    client.post("/ecu/fault", json={"ecu_name": "DoorECU", "fault_type": "timeout"})
    response = client.post("/ecu/fault/clear", json={"ecu_name": "DoorECU"})

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "ecu_name": "DoorECU"}

    status = client.get("/ecu/status").json()
    assert status["ecus"]["DoorECU"]["fault"] is None


def test_run_test() -> None:
    """Verify test run endpoint placeholder."""
    response = client.post("/test/run")

    assert response.status_code == 200
    assert response.json() == {
        "status": "started",
        "message": "test execution triggered",
    }
