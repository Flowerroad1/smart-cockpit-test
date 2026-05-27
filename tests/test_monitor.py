import os
import time
from pathlib import Path

import allure

from app.monitor.log_monitor import LogMonitor


@allure.feature("日志异常监控系统")
@allure.story("异常日志扫描")
@allure.severity(allure.severity_level.CRITICAL)
def test_scan_errors_returns_error_lines(tmp_path: Path) -> None:
    log_file = tmp_path / "system.log"
    log_file.write_text(
        "2026-05-28 00:00:00 - INFO - Startup complete\n"
        "2026-05-28 00:01:00 - ERROR - System failure detected\n"
        "2026-05-28 00:02:00 - WARNING - Timeout while waiting for camera\n"
        "2026-05-28 00:03:00 - INFO - Normal operation\n",
        encoding="utf-8",
    )

    monitor = LogMonitor(log_dir=str(tmp_path))
    error_lines = monitor.scan_errors()

    assert len(error_lines) == 2
    assert "System failure detected" in error_lines[0]
    assert "Timeout while waiting for camera" in error_lines[1]


@allure.feature("日志异常监控系统")
@allure.story("缺失日志文件处理")
@allure.severity(allure.severity_level.NORMAL)
def test_has_errors_returns_false_for_missing_file(tmp_path: Path) -> None:
    monitor = LogMonitor(log_dir=str(tmp_path))

    assert monitor.scan_errors() == []
    assert monitor.has_errors() is False


@allure.feature("日志异常监控系统")
@allure.story("异常状态判断")
@allure.severity(allure.severity_level.CRITICAL)
def test_has_errors_returns_true_when_error_present(tmp_path: Path) -> None:
    log_file = tmp_path / "system.log"
    log_file.write_text("2026-05-28 00:01:00 - ERROR - System failure detected\n", encoding="utf-8")

    monitor = LogMonitor(log_dir=str(tmp_path))

    assert monitor.has_errors() is True


@allure.feature("日志异常监控系统")
@allure.story("错误关键字大小写兼容")
@allure.severity(allure.severity_level.NORMAL)
def test_scan_errors_case_insensitive_error(tmp_path: Path) -> None:
    """Verify case-insensitive detection of ERROR keyword."""
    log_file = tmp_path / "system.log"
    log_file.write_text(
        "2026-05-28 00:01:00 - error - lowercase error\n"
        "2026-05-28 00:02:00 - Error - capitalized error\n"
        "2026-05-28 00:03:00 - ERROR - uppercase error\n",
        encoding="utf-8",
    )

    monitor = LogMonitor(log_dir=str(tmp_path))
    error_lines = monitor.scan_errors()

    assert len(error_lines) == 3


@allure.feature("日志异常监控系统")
@allure.story("崩溃关键字大小写兼容")
@allure.severity(allure.severity_level.NORMAL)
def test_scan_errors_case_insensitive_crash(tmp_path: Path) -> None:
    """Verify case-insensitive detection of Crash keyword."""
    log_file = tmp_path / "system.log"
    log_file.write_text(
        "2026-05-28 00:01:00 - crash detected\n"
        "2026-05-28 00:02:00 - Crash detected\n"
        "2026-05-28 00:03:00 - CRASH detected\n",
        encoding="utf-8",
    )

    monitor = LogMonitor(log_dir=str(tmp_path))
    error_lines = monitor.scan_errors()

    assert len(error_lines) == 3


@allure.feature("日志异常监控系统")
@allure.story("超时关键字大小写兼容")
@allure.severity(allure.severity_level.NORMAL)
def test_scan_errors_case_insensitive_timeout(tmp_path: Path) -> None:
    """Verify case-insensitive detection of Timeout keyword."""
    log_file = tmp_path / "system.log"
    log_file.write_text(
        "2026-05-28 00:01:00 - timeout occurred\n"
        "2026-05-28 00:02:00 - Timeout occurred\n"
        "2026-05-28 00:03:00 - TIMEOUT occurred\n",
        encoding="utf-8",
    )

    monitor = LogMonitor(log_dir=str(tmp_path))
    error_lines = monitor.scan_errors()

    assert len(error_lines) == 3


@allure.feature("日志异常监控系统")
@allure.story("实时监控生命周期")
@allure.severity(allure.severity_level.CRITICAL)
def test_monitoring_starts_and_stops(tmp_path: Path) -> None:
    """Verify start_monitoring and stop_monitoring methods work correctly."""
    log_file = tmp_path / "system.log"
    log_file.write_text("2026-05-28 00:00:00 - INFO - Startup\n", encoding="utf-8")

    monitor = LogMonitor(log_dir=str(tmp_path), scan_interval=0.1)

    assert not monitor._monitoring
    monitor.start_monitoring()
    assert monitor._monitoring

    time.sleep(0.2)
    monitor.stop_monitoring()
    assert not monitor._monitoring


@allure.feature("日志异常监控系统")
@allure.story("实时异常发现")
@allure.severity(allure.severity_level.CRITICAL)
def test_monitoring_detects_new_errors(tmp_path: Path) -> None:
    """Verify monitoring detects newly added errors to the log file."""
    log_file = tmp_path / "system.log"
    log_file.write_text("2026-05-28 00:00:00 - INFO - Startup\n", encoding="utf-8")

    monitor = LogMonitor(log_dir=str(tmp_path), scan_interval=0.1)
    monitor.start_monitoring()

    try:
        # Simulate adding an error to the log
        time.sleep(0.15)
        with log_file.open("a", encoding="utf-8") as f:
            f.write("2026-05-28 00:01:00 - ERROR - New error detected\n")

        time.sleep(0.2)
        # _reported_lines contains full log lines, so check if any contain the substring
        assert any("New error detected" in line for line in monitor._reported_lines)
    finally:
        monitor.stop_monitoring()


@allure.feature("日志异常监控系统")
@allure.story("重复告警抑制")
@allure.severity(allure.severity_level.NORMAL)
def test_monitoring_avoids_duplicate_alerts(tmp_path: Path) -> None:
    """Verify monitoring does not report the same line twice."""
    log_file = tmp_path / "system.log"
    log_file.write_text("2026-05-28 00:00:00 - ERROR - Persistent error\n", encoding="utf-8")

    monitor = LogMonitor(log_dir=str(tmp_path), scan_interval=0.1)
    reported_count = len(monitor._reported_lines)

    monitor.start_monitoring()

    try:
        time.sleep(0.5)  # Allow multiple scans

        # The same error should only appear once in reported_lines
        assert len(monitor._reported_lines) == 1
        assert "Persistent error" in list(monitor._reported_lines)[0]
    finally:
        monitor.stop_monitoring()

