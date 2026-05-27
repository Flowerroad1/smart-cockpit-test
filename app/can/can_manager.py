"""CAN bus manager for smart cockpit simulation."""

from __future__ import annotations

import queue
from dataclasses import dataclass
from typing import Dict, Optional

from app.logger.logger_manager import LoggerManager


@dataclass
class CanSignal:
    """Represents a CAN signal."""

    can_id: int
    name: str
    data: bytes


class CanManager:
    """Encapsulates CAN bus simulation using queue."""

    # Predefined vehicle signals
    SIGNALS: Dict[str, CanSignal] = {
        "Door Open": CanSignal(can_id=0x100, name="Door Open", data=b"\x01"),
        "AC ON": CanSignal(can_id=0x200, name="AC ON", data=b"\x01"),
        "Volume UP": CanSignal(can_id=0x300, name="Volume UP", data=b"\x01"),
    }

    def __init__(self) -> None:
        self._message_queue: queue.Queue = queue.Queue()
        self._logger = LoggerManager()

    def send_message(self, signal_name: str) -> None:
        """Send a CAN message by signal name."""
        if signal_name not in self.SIGNALS:
            self._logger.error(f"Send failed - Unknown signal: {signal_name}")
            raise ValueError(f"Unknown signal: {signal_name}")

        signal = self.SIGNALS[signal_name]
        self._message_queue.put(signal)
        self._logger.info(f"CAN message sent: {signal_name} (ID: 0x{signal.can_id:X})")

    def receive_message(self) -> Optional[CanSignal]:
        """Receive a CAN message from the queue."""
        try:
            signal = self._message_queue.get(timeout=1.0)
            self._logger.info(f"CAN message received: {signal.name} (ID: 0x{signal.can_id:X})")
            return signal
        except queue.Empty:
            return None

    def get_supported_signals(self) -> list[str]:
        """Return a list of supported signal names."""
        return list(self.SIGNALS.keys())
