#!/usr/bin/env bash
# MirrorBench launcher – works whether run directly or double-clicked.
# Creates .venv and installs PyQt6 automatically on first run.

set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

VENV=".venv"

# ── First-run setup ───────────────────────────────────────────────────────────
if [[ ! -f "$VENV/bin/python" ]]; then
    echo "First run: setting up virtual environment…"
    python3 -m venv "$VENV"
    "$VENV/bin/pip" install --quiet --upgrade pip
    "$VENV/bin/pip" install --quiet PyQt6
    echo "Setup complete."
fi

# ── Launch ────────────────────────────────────────────────────────────────────
exec "$VENV/bin/python" mirrorbench_gui.py "$@"
