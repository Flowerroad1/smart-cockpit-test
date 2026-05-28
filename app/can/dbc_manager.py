"""DBC protocol manager powered by cantools."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cantools

from app.logger.logger_manager import LoggerManager


class DbcManager:
    """Load and encode/decode CAN messages from a DBC file."""

    def __init__(self, dbc_path: str | Path = "dbc/smart_cockpit.dbc") -> None:
        self.dbc_path = Path(dbc_path)
        self._logger = LoggerManager()

        if not self.dbc_path.exists():
            self._logger.error(f"DBC error - file not found: {self.dbc_path}")
            raise FileNotFoundError(f"DBC file not found: {self.dbc_path}")

        self._db = cantools.database.load_file(str(self.dbc_path))
        self._logger.info(f"DBC loaded: {self.dbc_path}")

    def get_message_names(self) -> list[str]:
        """Return all message names defined in the DBC file."""
        return [message.name for message in self._db.messages]

    def encode_message(self, message_name: str, signals: dict[str, Any]) -> bytes:
        """Encode signal values into a CAN payload."""
        try:
            message = self._db.get_message_by_name(message_name)
        except KeyError as exc:
            self._logger.error(f"DBC error - message not found: {message_name}")
            raise ValueError(f"Message not found: {message_name}") from exc

        encoded = message.encode(signals)
        self._logger.info(f"DBC Message encoded: {message_name} -> {list(encoded)}")
        return encoded

    def decode_message(self, can_id: int, data: bytes) -> dict[str, Any]:
        """Decode a CAN payload into signal values."""
        message = self.get_message_by_frame_id(can_id)
        decoded = message.decode(data)
        self._logger.info(f"DBC Message decoded: 0x{can_id:X} -> {decoded}")
        return decoded

    def get_message_by_frame_id(self, can_id: int) -> Any:
        """Return a DBC message by CAN frame ID."""
        try:
            return self._db.get_message_by_frame_id(can_id)
        except KeyError as exc:
            self._logger.error(f"DBC error - CAN ID not found: 0x{can_id:X}")
            raise ValueError(f"CAN ID not found: 0x{can_id:X}") from exc
