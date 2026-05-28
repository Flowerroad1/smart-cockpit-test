"""FastAPI REST API for the smart cockpit test platform."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, CollectorRegistry, generate_latest
from pydantic import BaseModel

from app.can.ecu_simulator import EcuSimulator


app = FastAPI(title="Smart Cockpit Test API")
ecu_simulator = EcuSimulator()
metrics_registry = CollectorRegistry()

api_requests_total = Counter(
    "smart_cockpit_api_requests_total",
    "Total number of Smart Cockpit API requests.",
    registry=metrics_registry,
)
test_run_total = Counter(
    "smart_cockpit_test_run_total",
    "Total number of Smart Cockpit test run triggers.",
    registry=metrics_registry,
)
ecu_count = Gauge(
    "smart_cockpit_ecu_count",
    "Current number of simulated ECUs.",
    registry=metrics_registry,
)
fault_count = Gauge(
    "smart_cockpit_fault_count",
    "Current number of ECUs with injected faults.",
    registry=metrics_registry,
)


class SignalRequest(BaseModel):
    """Request body for updating an ECU signal."""

    ecu_name: str
    signal_name: str
    value: Any


class FaultRequest(BaseModel):
    """Request body for injecting an ECU fault."""

    ecu_name: str
    fault_type: str


class ClearFaultRequest(BaseModel):
    """Request body for clearing an ECU fault."""

    ecu_name: str


@app.middleware("http")
async def count_api_request(request: Request, call_next: Any) -> Response:
    """Count each API request for Prometheus metrics."""
    api_requests_total.inc()
    return await call_next(request)


def refresh_dynamic_metrics() -> None:
    """Refresh metrics derived from current ECU simulator state."""
    status = ecu_simulator.get_status()
    ecus = status["ecus"]
    ecu_count.set(len(ecus))
    fault_count.set(sum(1 for ecu in ecus.values() if ecu["fault"] is not None))


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health."""
    return {"status": "ok", "service": "smart-cockpit-test"}


@app.get("/ecu/status")
def ecu_status() -> dict[str, Any]:
    """Return current ECU simulator status."""
    return ecu_simulator.get_status()


@app.post("/ecu/signal")
def set_ecu_signal(request: SignalRequest) -> dict[str, Any]:
    """Update an ECU signal value."""
    try:
        ecu_simulator.set_signal(request.ecu_name, request.signal_name, request.value)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "status": "ok",
        "ecu_name": request.ecu_name,
        "signal_name": request.signal_name,
        "value": ecu_simulator.get_signal(request.ecu_name, request.signal_name),
    }


@app.post("/ecu/fault")
def inject_ecu_fault(request: FaultRequest) -> dict[str, str]:
    """Inject a fault into an ECU."""
    try:
        ecu_simulator.inject_fault(request.ecu_name, request.fault_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "status": "ok",
        "ecu_name": request.ecu_name,
        "fault_type": request.fault_type,
    }


@app.post("/ecu/fault/clear")
def clear_ecu_fault(request: ClearFaultRequest) -> dict[str, str]:
    """Clear an ECU fault."""
    try:
        ecu_simulator.clear_fault(request.ecu_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"status": "ok", "ecu_name": request.ecu_name}


@app.post("/test/run")
def run_test() -> dict[str, str]:
    """Trigger test execution placeholder."""
    test_run_total.inc()
    return {"status": "started", "message": "test execution triggered"}


@app.get("/metrics")
def metrics() -> Response:
    """Return Prometheus metrics."""
    refresh_dynamic_metrics()
    return Response(
        content=generate_latest(metrics_registry),
        media_type=CONTENT_TYPE_LATEST,
    )
