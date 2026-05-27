"""TCP socket communication package for the smart cockpit test platform."""

from .socket_client import SocketClient
from .socket_server import SocketServer

__all__ = ["SocketClient", "SocketServer"]
