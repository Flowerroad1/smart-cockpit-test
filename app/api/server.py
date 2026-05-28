"""FastAPI REST API for the smart cockpit test platform."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.can.ecu_simulator import EcuSimulator


app = FastAPI(title="Smart Cockpit Test API")
ecu_simulator = EcuSimulator()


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
    return {"status": "started", "message": "test execution triggered"}
