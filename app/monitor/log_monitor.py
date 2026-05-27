"""Monitor module for log-based error detection."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import List, Set


class LogMonitor:
    """Encapsulates log scanning and error detection logic with real-time monitoring."""

    ERROR_KEYWORDS = ["error", "crash", "reboot", "timeout"]

    def __init__(
        self, log_dir: str | Path = "logs", log_file: str = "system.log", scan_interval: float = 1.0
    ) -> None:
        self.log_path = Path(log_dir) / log_file
        self.scan_interval = scan_interval
        self._monitoring = False
        self._stop_event = threading.Event()
        self._monitor_thread: threading.Thread | None = None
        self._reported_lines: Set[str] = set()

    def scan_errors(self) -> List[str]:
        """Scan the log file and return lines containing error keywords."""
        if not self.log_path.exists() or not self.log_path.is_file():
            return []

        error_lines: List[str] = []
        with self.log_path.open("r", encoding="utf-8") as log_file:
            for line in log_file:
                if self._contains_error_keyword(line):
                    error_lines.append(line.rstrip("\n"))

        return error_lines

    def has_errors(self) -> bool:
        """Return True when error keywords are found in the log."""
        return len(self.scan_errors()) > 0

    def start_monitoring(self) -> None:
        """Start the real-time monitoring thread."""
        if self._monitoring:
            return

        self._monitoring = True
        self._stop_event.clear()
        self._reported_lines.clear()
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=False)
        self._monitor_thread.start()

    def stop_monitoring(self) -> None:
        """Stop the monitoring thread gracefully."""
        if not self._monitoring:
            return

        self._stop_event.set()
        if self._monitor_thread and self._monitor_thread.is_alive():
            self._monitor_thread.join(timeout=5.0)
        self._monitoring = False

    def _monitor_loop(self) -> None:
        """Main monitoring loop that periodically scans for errors."""
        while not self._stop_event.is_set():
            error_lines = self.scan_errors()

            for line in error_lines:
                if line not in self._reported_lines:
                    print(f"[ALERT] Error detected: {line}")
                    self._reported_lines.add(line)

            time.sleep(self.scan_interval)

    def _contains_error_keyword(self, line: str) -> bool:
        line_lower = line.lower()
        return any(keyword in line_lower for keyword in self.ERROR_KEYWORDS)
