#!/usr/bin/env bash
set -e

echo "[smart-cockpit-test] Preparing test output directories..."
mkdir -p reports/html
mkdir -p logs

echo "[smart-cockpit-test] Running pytest with HTML report..."
pytest --html=reports/html/report.html --self-contained-html

echo "[smart-cockpit-test] Test run completed. Report: reports/html/report.html"
