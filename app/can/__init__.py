"""CAN bus support package for the smart cockpit test platform."""

from .can_manager import CanManager, CanSignal
from .virtual_can_manager import VirtualCanManager, VirtualCanSignal

__all__ = ["CanManager", "CanSignal", "VirtualCanManager", "VirtualCanSignal"]
