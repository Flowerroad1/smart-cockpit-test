"""ECU simulator for smart cockpit CAN messages."""

from __future__ import annotations

import threading
from copy import deepcopy
from typing import Any

import can

from app.can.dbc_manager import DbcManager
from app.can.virtual_can_manager import VirtualCanManager
from app.logger.logger_manager import LoggerManager


class EcuSimulator:
    """Simulate smart cockpit ECUs over the virtual CAN bus."""

    VALID_FAULTS = {"timeout", "invalid_data", "offline"}

    def __init__(self, period: float = 1.0) -> None:
        self.period = period
        self._logger = LoggerManager()
        self._virtual_can = VirtualCanManager()
        self._dbc = DbcManager()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()

        self._ecus: dict[str, dict[str, Any]] = {
            "DoorECU": {
                "message_name": "DoorStatus",
                "can_id": 0x100,
                "signals": {"DoorOpen": 0},
                "fault": None,
            },
            "ACECU": {
                "message_name": "ACStatus",
                "can_id": 0x200,
                "signals": {"ACOn": 0, "Temperature": 22},
                "fault": None,
            },
            "AudioECU": {
                "message_name": "AudioStatus",
                "can_id": 0x300,
                "signals": {"Volume": 20},
                "fault": None,
            },
        }

    def start(self) -> None:
        """Start periodic ECU CAN message transmission."""
        if self._thread is not None and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._logger.info("ECU started")

    def stop(self) -> None:
        """Stop periodic ECU CAN message transmission."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=self.period + 1.0)
            self._thread = None
        self._logger.info("ECU stopped")

    def set_signal(self, ecu_name: str, signal_name: str, value: Any) -> None:
        """Set an ECU signal value."""
        with self._lock:
            ecu = self._get_ecu(ecu_name)
            if signal_name not in ecu["signals"]:
                self._logger.error(f"ECU error - signal not found: {ecu_name}.{signal_name}")
                raise ValueError(f"Signal not found: {ecu_name}.{signal_name}")
            ecu["signals"][signal_name] = value

    def get_signal(self, ecu_name: str, signal_name: str) -> Any:
        """Get an ECU signal value."""
        with self._lock:
            ecu = self._get_ecu(ecu_name)
            if signal_name not in ecu["signals"]:
                self._logger.error(f"ECU error - signal not found: {ecu_name}.{signal_name}")
                raise ValueError(f"Signal not found: {ecu_name}.{signal_name}")
            return ecu["signals"][signal_name]

    def inject_fault(self, ecu_name: str, fault_type: str) -> None:
        """Inject a supported fault into an ECU."""
        if fault_type not in self.VALID_FAULTS:
            self._logger.error(f"ECU error - fault not supported: {fault_type}")
            raise ValueError(f"Fault not supported: {fault_type}")

        with self._lock:
            ecu = self._get_ecu(ecu_name)
            ecu["fault"] = fault_type
        self._logger.info(f"ECU fault injected: {ecu_name} -> {fault_type}")

    def clear_fault(self, ecu_name: str) -> None:
        """Clear an ECU fault."""
        with self._lock:
            ecu = self._get_ecu(ecu_name)
            ecu["fault"] = None
        self._logger.info(f"ECU fault cleared: {ecu_name}")

    def get_status(self) -> dict[str, Any]:
        """Return simulator status and ECU state."""
        with self._lock:
            return {
                "running": self._thread is not None and self._thread.is_alive(),
                "period": self.period,
                "ecus": deepcopy(self._ecus),
            }

    def _run(self) -> None:
        while not self._stop_event.is_set():
            self._send_cycle()
            self._stop_event.wait(self.period)

    def _send_cycle(self) -> None:
        with self._lock:
            ecu_items = deepcopy(list(self._ecus.items()))

        for ecu_name, ecu in ecu_items:
            self._send_ecu_message(ecu_name, ecu)

    def _send_ecu_message(self, ecu_name: str, ecu: dict[str, Any]) -> None:
        fault = ecu["fault"]
        if fault in {"timeout", "offline"}:
            return

        if fault == "invalid_data":
            payload = b"\xFF" * 8
        else:
            payload = self._dbc.encode_message(ecu["message_name"], ecu["signals"])

        message = can.Message(
            arbitration_id=ecu["can_id"],
            data=payload,
            is_extended_id=False,
        )
        self._virtual_can._bus.send(message)
        self._logger.info(f"ECU message sent: {ecu_name} -> {ecu['message_name']}")

    def _get_ecu(self, ecu_name: str) -> dict[str, Any]:
        if ecu_name not in self._ecus:
            self._logger.error(f"ECU error - ECU not found: {ecu_name}")
            raise ValueError(f"ECU not found: {ecu_name}")
        return self._ecus[ecu_name]
