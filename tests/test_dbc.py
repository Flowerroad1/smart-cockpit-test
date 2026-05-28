"""Tests for DBC protocol manager."""

import pytest

from app.can.dbc_manager import DbcManager


def test_dbc_file_loads() -> None:
    """Verify the DBC file can be loaded."""
    manager = DbcManager()

    assert manager.get_message_by_frame_id(0x100).name == "DoorStatus"


def test_missing_dbc_file_raises_file_not_found() -> None:
    """Verify missing DBC files raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError, match="DBC file not found"):
        DbcManager("dbc/missing.dbc")


def test_get_message_names() -> None:
    """Verify DBC message names are available."""
    manager = DbcManager()

    assert manager.get_message_names() == ["DoorStatus", "ACStatus", "AudioStatus"]


def test_door_status_encode_decode() -> None:
    """Verify DoorStatus encode and decode."""
    manager = DbcManager()

    encoded = manager.encode_message("DoorStatus", {"DoorOpen": 1})
    decoded = manager.decode_message(0x100, encoded)

    assert isinstance(encoded, bytes)
    assert decoded == {"DoorOpen": 1}


def test_ac_status_encode_decode() -> None:
    """Verify ACStatus encode and decode."""
    manager = DbcManager()

    encoded = manager.encode_message("ACStatus", {"ACOn": 1, "Temperature": 24})
    decoded = manager.decode_message(0x200, encoded)

    assert isinstance(encoded, bytes)
    assert decoded == {"ACOn": 1, "Temperature": 24}


def test_audio_status_encode_decode() -> None:
    """Verify AudioStatus encode and decode."""
    manager = DbcManager()

    encoded = manager.encode_message("AudioStatus", {"Volume": 60})
    decoded = manager.decode_message(0x300, encoded)

    assert isinstance(encoded, bytes)
    assert decoded == {"Volume": 60}


def test_missing_message_name_raises_value_error() -> None:
    """Verify unknown DBC message names raise ValueError."""
    manager = DbcManager()

    with pytest.raises(ValueError, match="Message not found: MissingStatus"):
        manager.encode_message("MissingStatus", {})


def test_missing_can_id_raises_value_error() -> None:
    """Verify unknown CAN IDs raise ValueError."""
    manager = DbcManager()

    with pytest.raises(ValueError, match="CAN ID not found: 0x999"):
        manager.decode_message(0x999, b"\x00" * 8)
