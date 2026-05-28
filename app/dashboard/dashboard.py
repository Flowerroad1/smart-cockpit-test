"""Streamlit dashboard for the smart cockpit test platform."""

from __future__ import annotations

from typing import Any

import requests
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000"
REPORT_PATH = "reports/html/report.html"


def call_api(method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Call the FastAPI service and return JSON data."""
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(method, url, json=payload, timeout=3.0)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        return {
            "error": "API service is not available. Please start FastAPI first.",
            "detail": str(exc),
        }


def get_health() -> dict[str, Any]:
    """Fetch API health status."""
    return call_api("GET", "/health")


def get_ecu_status() -> dict[str, Any]:
    """Fetch ECU simulator status."""
    return call_api("GET", "/ecu/status")


def set_ecu_signal(ecu_name: str, signal_name: str, value: Any) -> dict[str, Any]:
    """Set an ECU signal through the API."""
    return call_api(
        "POST",
        "/ecu/signal",
        {"ecu_name": ecu_name, "signal_name": signal_name, "value": value},
    )


def inject_fault(ecu_name: str, fault_type: str) -> dict[str, Any]:
    """Inject an ECU fault through the API."""
    return call_api(
        "POST",
        "/ecu/fault",
        {"ecu_name": ecu_name, "fault_type": fault_type},
    )


def clear_fault(ecu_name: str) -> dict[str, Any]:
    """Clear an ECU fault through the API."""
    return call_api("POST", "/ecu/fault/clear", {"ecu_name": ecu_name})


def trigger_test_run() -> dict[str, Any]:
    """Trigger test execution through the API."""
    return call_api("POST", "/test/run")


def render_result(result: dict[str, Any]) -> None:
    """Render API response data."""
    if "error" in result:
        st.warning(result["error"])
        st.caption(result.get("detail", ""))
    else:
        st.json(result)


def render_dashboard() -> None:
    """Render the Streamlit dashboard."""
    st.set_page_config(page_title="Smart Cockpit Test Dashboard", layout="wide")
    st.title("Smart Cockpit Test Dashboard")

    st.subheader("API Health")
    render_result(get_health())

    st.subheader("ECU Status")
    render_result(get_ecu_status())

    st.subheader("Set ECU Signal")
    with st.form("set_ecu_signal_form"):
        signal_ecu = st.selectbox("ECU", ["DoorECU", "ACECU", "AudioECU"])
        signal_name = st.text_input("Signal Name", "DoorOpen")
        signal_value = st.number_input("Value", value=1, step=1)
        submitted = st.form_submit_button("Set Signal")
        if submitted:
            render_result(set_ecu_signal(signal_ecu, signal_name, signal_value))

    st.subheader("Inject Fault")
    with st.form("inject_fault_form"):
        fault_ecu = st.selectbox("Fault ECU", ["DoorECU", "ACECU", "AudioECU"])
        fault_type = st.selectbox("Fault Type", ["timeout", "invalid_data", "offline"])
        submitted = st.form_submit_button("Inject Fault")
        if submitted:
            render_result(inject_fault(fault_ecu, fault_type))

    st.subheader("Clear Fault")
    with st.form("clear_fault_form"):
        clear_ecu = st.selectbox("Clear Fault ECU", ["DoorECU", "ACECU", "AudioECU"])
        submitted = st.form_submit_button("Clear Fault")
        if submitted:
            render_result(clear_fault(clear_ecu))

    st.subheader("Test Execution")
    if st.button("Trigger Test Run"):
        render_result(trigger_test_run())

    st.subheader("Test Report")
    st.code(REPORT_PATH)


if __name__ == "__main__":
    render_dashboard()
