#!/usr/bin/env bash
set -e

echo "[smart-cockpit-test] Starting FastAPI service on 0.0.0.0:8000..."
uvicorn app.api.server:app --host 0.0.0.0 --port 8000
