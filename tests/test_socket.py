"""Tests for TCP socket communication simulation."""

import time

import allure

from app.socket import SocketClient, SocketServer


def wait_for_message(server: SocketServer, message: str, timeout: float = 2.0) -> bool:
    """Wait until the server records the expected message."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if message in server.received_messages:
            return True
        time.sleep(0.02)
    return False


@allure.feature("Socket 车机通信模拟系统")
@allure.story("Client 消息发送")
@allure.severity(allure.severity_level.CRITICAL)
def test_client_can_send_message() -> None:
    server = SocketServer(host="127.0.0.1", port=0)
    client = None

    try:
        server.start()
        client = SocketClient(host="127.0.0.1", port=server.bound_port)
        client.connect()

        ack = client.send_message("cockpit_status:ready")

        assert ack == "ACK"
    finally:
        if client is not None:
            client.close()
        server.stop()


@allure.feature("Socket 车机通信模拟系统")
@allure.story("Server 消息接收")
@allure.severity(allure.severity_level.CRITICAL)
def test_server_can_receive_message() -> None:
    server = SocketServer(host="127.0.0.1", port=0)
    client = None

    try:
        server.start()
        client = SocketClient(host="127.0.0.1", port=server.bound_port)
        client.connect()
        client.send_message("cockpit_status:ready")

        assert wait_for_message(server, "cockpit_status:ready")
    finally:
        if client is not None:
            client.close()
        server.stop()


@allure.feature("Socket 车机通信模拟系统")
@allure.story("ACK 应答")
@allure.severity(allure.severity_level.CRITICAL)
def test_ack_response_is_returned() -> None:
    server = SocketServer(host="127.0.0.1", port=0)
    client = None

    try:
        server.start()
        client = SocketClient(host="127.0.0.1", port=server.bound_port)
        client.connect()

        assert client.send_message("ping") == "ACK"
    finally:
        if client is not None:
            client.close()
        server.stop()


@allure.feature("Socket 车机通信模拟系统")
@allure.story("Server 生命周期")
@allure.severity(allure.severity_level.NORMAL)
def test_server_stop_exits_thread() -> None:
    server = SocketServer(host="127.0.0.1", port=0)

    server.start()
    assert server.is_running

    server.stop()

    assert not server.is_running
    assert server._thread is not None
    assert not server._thread.is_alive()
