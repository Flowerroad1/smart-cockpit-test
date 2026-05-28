"""Tests for ECU simulator."""

import time

from app.can.ecu_simulator import EcuSimulator


def test_ecu_initial_state() -> None:
    """Verify ECU simulator initial state."""
    simulator = EcuSimulator(period=0.05)
    status = simulator.get_status()

    assert status["running"] is False
    assert status["ecus"]["DoorECU"]["signals"]["DoorOpen"] == 0
    assert status["ecus"]["ACECU"]["signals"]["Temperature"] == 22
    assert status["ecus"]["AudioECU"]["signals"]["Volume"] == 20


def test_set_signal_and_get_signal() -> None:
    """Verify ECU signal update and readback."""
    simulator = EcuSimulator(period=0.05)

    simulator.set_signal("DoorECU", "DoorOpen", 1)
    simulator.set_signal("ACECU", "Temperature", 24)

    assert simulator.get_signal("DoorECU", "DoorOpen") == 1
    assert simulator.get_signal("ACECU", "Temperature") == 24


def test_start_and_stop() -> None:
    """Verify ECU simulator can start and stop."""
    simulator = EcuSimulator(period=0.05)

    simulator.start()
    time.sleep(0.1)
    assert simulator.get_status()["running"] is True

    simulator.stop()
    assert simulator.get_status()["running"] is False


def test_timeout_fault() -> None:
    """Verify timeout fault injection."""
    simulator = EcuSimulator(period=0.05)

    simulator.inject_fault("DoorECU", "timeout")

    assert simulator.get_status()["ecus"]["DoorECU"]["fault"] == "timeout"


def test_invalid_data_fault() -> None:
    """Verify invalid data fault injection."""
    simulator = EcuSimulator(period=0.05)

    simulator.inject_fault("ACECU", "invalid_data")

    assert simulator.get_status()["ecus"]["ACECU"]["fault"] == "invalid_data"


def test_offline_fault() -> None:
    """Verify offline fault injection."""
    simulator = EcuSimulator(period=0.05)

    simulator.inject_fault("AudioECU", "offline")

    assert simulator.get_status()["ecus"]["AudioECU"]["fault"] == "offline"


def test_clear_fault() -> None:
    """Verify ECU fault clearing."""
    simulator = EcuSimulator(period=0.05)

    simulator.inject_fault("DoorECU", "timeout")
    simulator.clear_fault("DoorECU")

    assert simulator.get_status()["ecus"]["DoorECU"]["fault"] is None


def test_get_status() -> None:
    """Verify status includes all ECU state."""
    simulator = EcuSimulator(period=0.05)

    simulator.set_signal("AudioECU", "Volume", 42)
    simulator.inject_fault("AudioECU", "offline")
    status = simulator.get_status()

    assert status["period"] == 0.05
    assert set(status["ecus"].keys()) == {"DoorECU", "ACECU", "AudioECU"}
    assert status["ecus"]["AudioECU"]["signals"]["Volume"] == 42
    assert status["ecus"]["AudioECU"]["fault"] == "offline"
