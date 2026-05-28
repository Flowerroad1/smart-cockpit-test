"""Virtual CAN bus manager powered by python-can."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import can

from app.logger.logger_manager import LoggerManager


@dataclass(frozen=True)
class VirtualCanSignal:
    """Represents a real-style CAN signal definition."""

    can_id: int
    name: str
    data: list[int]


class VirtualCanManager:
    """Manage CAN messages on python-can's virtual interface."""

    SIGNALS: Dict[str, VirtualCanSignal] = {
        "Door Open": VirtualCanSignal(
            can_id=0x100,
            name="Door Open",
            data=[0x01, 0x00, 0x00, 0x00],
        ),
        "AC ON": VirtualCanSignal(
            can_id=0x200,
            name="AC ON",
            data=[0x01, 0x18, 0x00, 0x00],
        ),
        "Volume UP": VirtualCanSignal(
            can_id=0x300,
            name="Volume UP",
            data=[0x01, 0x00, 0x00, 0x00],
        ),
    }

    def __init__(self) -> None:
        self._logger = LoggerManager()
        self._bus = can.interface.Bus(
            interface="virtual",
            channel="smart_cockpit",
            receive_own_messages=True,
        )

    def get_supported_signals(self) -> list[str]:
        """Return supported virtual CAN signal names."""
        return list(self.SIGNALS.keys())

    def build_message(self, signal_name: str) -> can.Message:
        """Build a python-can message for a supported signal."""
        if signal_name not in self.SIGNALS:
            self._logger.error(f"Virtual CAN error - Unknown signal: {signal_name}")
            raise ValueError(f"Unknown signal: {signal_name}")

        signal = self.SIGNALS[signal_name]
        return can.Message(
            arbitration_id=signal.can_id,
            data=signal.data,
            is_extended_id=False,
        )

    def send_message(self, signal_name: str) -> can.Message:
        """Send a virtual CAN message and return the sent message."""
        message = self.build_message(signal_name)
        try:
            self._bus.send(message)
            self._logger.info(
                f"Virtual CAN message sent: {signal_name} (ID: 0x{message.arbitration_id:X})"
            )
            return message
        except can.CanError as exc:
            self._logger.error(f"Virtual CAN error - message sent failed: {exc}")
            raise

    def receive_message(self, timeout: float = 1.0) -> Optional[can.Message]:
        """Receive a virtual CAN message, or None after timeout."""
        try:
            message = self._bus.recv(timeout=timeout)
        except can.CanError as exc:
            self._logger.error(f"Virtual CAN error - message received failed: {exc}")
            raise

        if message is not None:
            self._logger.info(
                f"Virtual CAN message received: ID 0x{message.arbitration_id:X}, data {list(message.data)}"
            )
        return message

    def shutdown(self) -> None:
        """Release the virtual CAN bus."""
        self._bus.shutdown()
