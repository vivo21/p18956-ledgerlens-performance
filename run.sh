#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
  PYTHON=".venv/bin/python"
elif [ -x ".venv/Scripts/python.exe" ]; then
  PYTHON=".venv/Scripts/python.exe"
else
  BASE_PY="${PYTHON:-python3}"
  if ! command -v "$BASE_PY" >/dev/null 2>&1; then
    BASE_PY="python"
  fi
  "$BASE_PY" -m venv .venv
  if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
  else
    PYTHON=".venv/Scripts/python.exe"
  fi
fi
"$PYTHON" -m pip install --disable-pip-version-check -q -r requirements.txt
exec "$PYTHON" verifier/run.py
