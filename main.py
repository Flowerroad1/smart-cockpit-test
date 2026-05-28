"""Entry point for the smart cockpit automated test platform."""

import time

from app import can, monitor, serial, report
from app.can import CanManager, DbcManager, EcuSimulator, VirtualCanManager
from app.logger.logger_manager import LoggerManager
from app.monitor.log_monitor import LogMonitor
from app.socket import SocketClient, SocketServer


def main() -> None:
    """Start the Smart Cockpit Test application."""
    logger = LoggerManager()
    logger.info("System Boot Success")
    logger.warning("Camera Delay Warning")
    logger.error("Bluetooth Crash Detected")

    # Demonstrate static error scanning
    log_scanner = LogMonitor()
    if log_scanner.has_errors():
        print("[OK] Static scan detected errors in system.log")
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

    print(f"[OK] Supported signals: {can_mgr.get_supported_signals()}")

    can_mgr.send_message("Door Open")
    can_mgr.send_message("AC ON")
    can_mgr.send_message("Volume UP")

    print("Receiving CAN messages:")
    for _ in range(3):
        msg = can_mgr.receive_message()
        if msg:
            print(f"  - {msg.name}: 0x{msg.can_id:X}")

    # Demonstrate python-can virtual CAN bus
    print("\nDemonstrating virtual CAN bus...")
    virtual_can_mgr = VirtualCanManager()
    try:
        print(f"[OK] Virtual CAN supported signals: {virtual_can_mgr.get_supported_signals()}")
        sent_msg = virtual_can_mgr.send_message("Door Open")
        received_msg = virtual_can_mgr.receive_message(timeout=1.0)
        if received_msg:
            print(
                "  - Sent/received virtual CAN: "
                f"0x{sent_msg.arbitration_id:X} {list(received_msg.data)}"
            )
    finally:
        virtual_can_mgr.shutdown()

    # Demonstrate DBC encode/decode
    print("\nDemonstrating DBC protocol parsing...")
    dbc_mgr = DbcManager()
    door_payload = dbc_mgr.encode_message("DoorStatus", {"DoorOpen": 1})
    door_decoded = dbc_mgr.decode_message(0x100, door_payload)
    print(f"  - DoorStatus: {door_decoded}")

    ac_payload = dbc_mgr.encode_message("ACStatus", {"ACOn": 1, "Temperature": 24})
    ac_decoded = dbc_mgr.decode_message(0x200, ac_payload)
    print(f"  - ACStatus: {ac_decoded}")

    # Demonstrate ECU simulator
    print("\nDemonstrating ECU simulator...")
    ecu_simulator = EcuSimulator()
    try:
        ecu_simulator.start()
        ecu_simulator.set_signal("DoorECU", "DoorOpen", 1)
        ecu_simulator.set_signal("ACECU", "Temperature", 24)
        ecu_simulator.inject_fault("DoorECU", "timeout")
        ecu_simulator.clear_fault("DoorECU")
        print(f"  - ECU status: {ecu_simulator.get_status()}")
    finally:
        ecu_simulator.stop()

    # Demonstrate TCP socket communication
    print("\nDemonstrating socket communication...")
    socket_server = SocketServer()
    socket_client = SocketClient()

    try:
        socket_server.start()
        socket_client.connect()
        ack = socket_client.send_message("cockpit_status:ready")
        print(f"Socket response: {ack}")
        print(f"Server received: {socket_server.received_messages}")
    finally:
        socket_client.close()
        socket_server.stop()

    print("\n[OK] Smart Cockpit Test platform initialized.")


if __name__ == "__main__":
    main()
