#!/usr/bin/env sh
# One-time local setup (macOS / Linux / Git Bash). Safe to re-run.
set -eu
cd "$(dirname "$0")/.."

PY="${PYTHON:-python3}"
[ -d .venv ] || "$PY" -m venv .venv
if [ -x .venv/bin/python ]; then VPY=.venv/bin/python; else VPY=.venv/Scripts/python.exe; fi

"$VPY" -m pip install --upgrade pip
"$VPY" -m pip install -e ".[dev]"
"$VPY" -m pip install -e ./ml-engine || echo "ml-engine install skipped (optional)"

[ -f .env ] || cp .env.example .env
mkdir -p var/data var/models

if command -v npm >/dev/null 2>&1; then
  npm --prefix frontend ci
else
  echo "npm not found: install Node.js 20+ to run the frontend"
fi

"$VPY" scripts/check_env.py
echo "Done. Next: $VPY scripts/seed_dev.py"
