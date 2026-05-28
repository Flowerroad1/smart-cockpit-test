"""Tests for Streamlit dashboard module structure."""

from pathlib import Path

from app.dashboard import dashboard


def test_dashboard_file_exists() -> None:
    """Verify dashboard file exists."""
    assert Path("app/dashboard/dashboard.py").exists()


def test_dashboard_api_functions_exist() -> None:
    """Verify dashboard HTTP helper functions exist."""
    assert callable(dashboard.call_api)
    assert callable(dashboard.get_health)
    assert callable(dashboard.get_ecu_status)
    assert callable(dashboard.set_ecu_signal)
    assert callable(dashboard.inject_fault)
    assert callable(dashboard.clear_fault)
    assert callable(dashboard.trigger_test_run)


def test_dashboard_render_functions_exist() -> None:
    """Verify dashboard render functions exist."""
    assert callable(dashboard.render_result)
    assert callable(dashboard.render_dashboard)


def test_dashboard_constants() -> None:
    """Verify dashboard API and report paths."""
    assert dashboard.API_BASE_URL == "http://127.0.0.1:8000"
    assert dashboard.REPORT_PATH == "reports/html/report.html"
