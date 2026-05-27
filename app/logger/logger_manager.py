"""Logger manager for smart cockpit test automation."""

import logging
from logging import Logger
from pathlib import Path


class LoggerManager:
    """Encapsulates application logging configuration."""

    def __init__(self, name: str = "smart_cockpit", log_dir: str | Path = "logs", log_file: str = "system.log") -> None:
        self.log_dir = Path(log_dir)
        self.log_path = self.log_dir / log_file
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        self._configure_handlers()

    def _configure_handlers(self) -> None:
        if self.logger.handlers:
            return

        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

        file_handler = logging.FileHandler(self.log_path, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def info(self, message: str) -> None:
        """Log an INFO level message."""
        self.logger.info(message)

    def warning(self, message: str) -> None:
        """Log a WARNING level message."""
        self.logger.warning(message)

    def error(self, message: str) -> None:
        """Log an ERROR level message."""
        self.logger.error(message)
