#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."

if [ ! -d .venv ]; then
  python3 -m venv .venv || {
    echo "python3 -m venv failed. On Ubuntu install python3.12-venv, or use the get-pip fallback after venv creates python." >&2
    exit 1
  }
fi

if ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
  echo "pip is missing in .venv; bootstrapping pip with get-pip.py"
  curl -fsSL https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
  .venv/bin/python /tmp/get-pip.py
fi

.venv/bin/python -m pip install -r backend/app/requirements.txt

if [ ! -d frontend/node_modules ]; then
  (cd frontend && npm ci)
fi

echo "Ready. Start with: make main"
