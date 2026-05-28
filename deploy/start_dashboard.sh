#!/usr/bin/env bash
set -e

echo "[smart-cockpit-test] Starting Streamlit dashboard on 0.0.0.0:8501..."
streamlit run app/dashboard/dashboard.py --server.address 0.0.0.0 --server.port 8501
