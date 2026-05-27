"""TCP socket server for smart cockpit communication simulation."""

from __future__ import annotations

import socket
import threading
from typing import Optional

from app.logger.logger_manager import LoggerManager


class SocketServer:
    """TCP server that records received cockpit messages and returns ACK."""

    ACK_MESSAGE = "ACK"
    BUFFER_SIZE = 1024

    def __init__(self, host: str = "127.0.0.1", port: int = 5001) -> None:
        self.host = host
        self.port = port
        self.received_messages: list[str] = []

        self._logger = LoggerManager()
        self._server_socket: Optional[socket.socket] = None
        self._thread: Optional[threading.Thread] = None
        self._running = threading.Event()
        self._messages_lock = threading.Lock()

    @property
    def is_running(self) -> bool:
        """Return whether the server accept loop is active."""
        return self._running.is_set()

    @property
    def bound_port(self) -> int:
        """Return the actual bound port, useful when initialized with port 0."""
        return self.port

    def start(self) -> None:
        """Start the TCP server in a background thread."""
        if self.is_running:
            self._logger.warning("Socket server already running")
            return

        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind((self.host, self.port))
            server_socket.listen()
            server_socket.settimeout(0.2)

            self._server_socket = server_socket
            self.port = server_socket.getsockname()[1]
            self._running.set()
            self._thread = threading.Thread(target=self._serve_forever, name="SocketServerThread", daemon=True)
            self._thread.start()
            self._logger.info(f"Socket server started on {self.host}:{self.port}")
        except OSError as exc:
            self._logger.error(f"Socket server start failed: {exc}")
            self._cleanup_socket()
            raise

    def stop(self) -> None:
        """Stop the TCP server and wait for the background thread to exit."""
        if not self.is_running and self._server_socket is None:
            return

        self._running.clear()
        self._cleanup_socket()

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

        self._logger.info("Socket server stopped")

    def _serve_forever(self) -> None:
        while self._running.is_set():
            try:
                if self._server_socket is None:
                    break

                client_socket, client_address = self._server_socket.accept()
                self._logger.info(f"Socket client connected: {client_address}")
                self._handle_client(client_socket)
            except socket.timeout:
                continue
            except OSError as exc:
                if self._running.is_set():
                    self._logger.error(f"Socket server accept failed: {exc}")
                break
            except Exception as exc:
                self._logger.error(f"Socket server unexpected error: {exc}")

    def _handle_client(self, client_socket: socket.socket) -> None:
        with client_socket:
            client_socket.settimeout(2.0)
            try:
                data = client_socket.recv(self.BUFFER_SIZE)
                if not data:
                    return

                message = data.decode("utf-8")
                with self._messages_lock:
                    self.received_messages.append(message)

                self._logger.info(f"Socket server received message: {message}")
                client_socket.sendall(self.ACK_MESSAGE.encode("utf-8"))
            except (OSError, UnicodeDecodeError) as exc:
                self._logger.error(f"Socket server client handling failed: {exc}")

    def _cleanup_socket(self) -> None:
        if self._server_socket is None:
            return

        try:
            self._server_socket.close()
        except OSError as exc:
            self._logger.error(f"Socket server close failed: {exc}")
        finally:
            self._server_socket = None
