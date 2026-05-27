"""TCP socket client for smart cockpit communication simulation."""

from __future__ import annotations

import socket
from typing import Optional

from app.logger.logger_manager import LoggerManager


class SocketClient:
    """TCP client that sends cockpit messages and receives ACK responses."""

    BUFFER_SIZE = 1024

    def __init__(self, host: str = "127.0.0.1", port: int = 5001, timeout: float = 2.0) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout

        self._logger = LoggerManager()
        self._client_socket: Optional[socket.socket] = None

    def connect(self) -> None:
        """Connect to the configured TCP server."""
        if self._client_socket is not None:
            self._logger.warning("Socket client already connected")
            return

        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(self.timeout)
            client_socket.connect((self.host, self.port))
            self._client_socket = client_socket
            self._logger.info(f"Socket client connected to {self.host}:{self.port}")
        except OSError as exc:
            self._logger.error(f"Socket client connect failed: {exc}")
            self._client_socket = None
            raise

    def send_message(self, message: str) -> str:
        """Send a message to the server and return the ACK response."""
        if self._client_socket is None:
            raise RuntimeError("Socket client is not connected")

        try:
            self._client_socket.sendall(message.encode("utf-8"))
            self._logger.info(f"Socket client sent message: {message}")

            ack = self._client_socket.recv(self.BUFFER_SIZE).decode("utf-8")
            self._logger.info(f"Socket client received response: {ack}")
            return ack
        except OSError as exc:
            self._logger.error(f"Socket client send failed: {exc}")
            raise

    def close(self) -> None:
        """Close the client socket."""
        if self._client_socket is None:
            return

        try:
            self._client_socket.close()
            self._logger.info("Socket client closed")
        except OSError as exc:
            self._logger.error(f"Socket client close failed: {exc}")
        finally:
            self._client_socket = None
