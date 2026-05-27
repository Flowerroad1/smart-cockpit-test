"""Tests for CAN bus manager."""

import allure
import pytest

from app.can.can_manager import CanManager, CanSignal


@allure.feature("CAN 总线模拟系统")
@allure.story("支持信号查询")
@allure.severity(allure.severity_level.NORMAL)
def test_get_supported_signals() -> None:
    """Verify supported signals are correctly defined."""
    manager = CanManager()
    signals = manager.get_supported_signals()

    assert len(signals) == 3
    assert "Door Open" in signals
    assert "AC ON" in signals
    assert "Volume UP" in signals


@allure.feature("CAN 总线模拟系统")
@allure.story("CAN 消息发送与接收")
@allure.severity(allure.severity_level.CRITICAL)
def test_send_and_receive_message() -> None:
    """Verify sending and receiving CAN messages."""
    manager = CanManager()

    # Send a message
    manager.send_message("Door Open")

    # Receive the message
    received = manager.receive_message()

    assert received is not None
    assert received.name == "Door Open"
    assert received.can_id == 0x100
    assert received.data == b"\x01"


@allure.feature("CAN 总线模拟系统")
@allure.story("异常信号处理")
@allure.severity(allure.severity_level.NORMAL)
def test_send_unknown_signal_raises_error() -> None:
    """Verify that sending unknown signal raises ValueError."""
    manager = CanManager()

    with pytest.raises(ValueError, match="Unknown signal: Invalid Signal"):
        manager.send_message("Invalid Signal")


@allure.feature("CAN 总线模拟系统")
@allure.story("空队列接收")
@allure.severity(allure.severity_level.MINOR)
def test_receive_empty_queue_returns_none() -> None:
    """Verify that receiving from empty queue returns None."""
    manager = CanManager()

    received = manager.receive_message()

    assert received is None


@allure.feature("CAN 总线模拟系统")
@allure.story("CAN 消息顺序处理")
@allure.severity(allure.severity_level.CRITICAL)
def test_multiple_message_send_and_receive() -> None:
    """Verify multiple messages can be sent and received in order."""
    manager = CanManager()

    # Send multiple messages
    manager.send_message("Door Open")
    manager.send_message("AC ON")
    manager.send_message("Volume UP")

    # Receive messages in FIFO order
    msg1 = manager.receive_message()
    msg2 = manager.receive_message()
    msg3 = manager.receive_message()

    assert msg1.name == "Door Open"
    assert msg2.name == "AC ON"
    assert msg3.name == "Volume UP"


@allure.feature("CAN 总线模拟系统")
@allure.story("CAN 信号数据结构")
@allure.severity(allure.severity_level.NORMAL)
def test_can_signal_dataclass() -> None:
    """Verify CanSignal dataclass is correctly structured."""
    signal = CanSignal(can_id=0x100, name="Test Signal", data=b"\x01")

    assert signal.can_id == 0x100
    assert signal.name == "Test Signal"
    assert signal.data == b"\x01"
