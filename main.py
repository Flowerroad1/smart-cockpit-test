"""Entry point for the smart cockpit automated test platform."""

import time

from app import can, monitor, serial, report
from app.can import CanManager
from app.logger.logger_manager import LoggerManager
from app.monitor.log_monitor import LogMonitor


def main() -> None:
    """Start the Smart Cockpit Test application."""
    logger = LoggerManager()
    logger.info("System Boot Success")
    logger.warning("Camera Delay Warning")
    logger.error("Bluetooth Crash Detected")

    # Demonstrate static error scanning
    log_scanner = LogMonitor()
    if log_scanner.has_errors():
        print("✓ Static scan detected errors in system.log")
    else:
        print("No errors detected in static scan.")

    # Demonstrate real-time monitoring
    print("\nStarting real-time monitoring (3 seconds)...")
    monitor_rt = LogMonitor()
    monitor_rt.start_monitoring()

    try:
        time.sleep(3)
    finally:
        monitor_rt.stop_monitoring()

    # Demonstrate CAN bus simulation
    print("\nDemonstrating CAN bus simulation...")
    can_mgr = CanManager()

    print(f"✓ Supported signals: {can_mgr.get_supported_signals()}")

    can_mgr.send_message("Door Open")
    can_mgr.send_message("AC ON")
    can_mgr.send_message("Volume UP")

    print("Receiving CAN messages:")
    for _ in range(3):
        msg = can_mgr.receive_message()
        if msg:
            print(f"  - {msg.name}: 0x{msg.can_id:X}")

    print("\n✓ Smart Cockpit Test platform initialized.")


if __name__ == "__main__":
    main()
