"""Tests for python-can virtual CAN manager."""

import pytest

from app.can.virtual_can_manager import VirtualCanManager


def test_virtual_can_supported_signals() -> None:
    """Verify supported virtual CAN signals."""
    manager = VirtualCanManager()
    try:
        signals = manager.get_supported_signals()

        assert signals == ["Door Open", "AC ON", "Volume UP"]
    finally:
        manager.shutdown()


def test_virtual_can_build_message() -> None:
    """Verify building a real-style CAN message."""
    manager = VirtualCanManager()
    try:
        message = manager.build_message("AC ON")

        assert message.arbitration_id == 0x200
        assert list(message.data) == [0x01, 0x18, 0x00, 0x00]
        assert message.is_extended_id is False
    finally:
        manager.shutdown()


def test_virtual_can_send_and_receive() -> None:
    """Verify sending and receiving on virtual CAN bus."""
    manager = VirtualCanManager()
    try:
        sent = manager.send_message("Door Open")
        received = manager.receive_message(timeout=1.0)

        assert received is not None
        assert sent.arbitration_id == 0x100
        assert received.arbitration_id == 0x100
        assert list(received.data) == [0x01, 0x00, 0x00, 0x00]
    finally:
        manager.shutdown()


def test_virtual_can_unknown_signal_raises_value_error() -> None:
    """Verify unknown virtual CAN signals raise ValueError."""
    manager = VirtualCanManager()
    try:
        with pytest.raises(ValueError, match="Unknown signal: Invalid Signal"):
            manager.send_message("Invalid Signal")
    finally:
        manager.shutdown()


def test_virtual_can_receive_timeout_returns_none() -> None:
    """Verify receive timeout returns None when no message arrives."""
    manager = VirtualCanManager()
    try:
        received = manager.receive_message(timeout=0.01)

        assert received is None
    finally:
        manager.shutdown()
