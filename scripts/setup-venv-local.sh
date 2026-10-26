#!/usr/bin/env sh
set -eu
umask 0002

cd "$(dirname "$0")/.."

. ./scripts/load-local-env.sh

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

if ! command -v node >/dev/null 2>&1; then
  echo "Missing node. Install Node.js 20+ system-wide, for example using NodeSource." >&2
  echo "  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -" >&2
  echo "  sudo apt-get install -y nodejs" >&2
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "Missing npm. Install Node.js 20+ system-wide, for example using NodeSource." >&2
  echo "  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -" >&2
  echo "  sudo apt-get install -y nodejs" >&2
  exit 1
fi

node_version="$(node -p 'process.versions.node')"
node_major="${node_version%%.*}"
node_rest="${node_version#*.}"
node_minor="${node_rest%%.*}"
node_patch="${node_version##*.}"
if [ "$node_major" -lt 18 ] || { [ "$node_major" -eq 18 ] && { [ "$node_minor" -lt 20 ] || { [ "$node_minor" -eq 20 ] && [ "$node_patch" -lt 8 ]; }; }; }; then
  echo "Node.js $node_version is too old. Astro requires >=18.20.8. Install Node.js 20+ system-wide:" >&2
  echo "  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -" >&2
  echo "  sudo apt-get install -y nodejs" >&2
  exit 1
fi

.venv/bin/python -m pip install -r backend/requirements-dev.txt

if [ ! -d frontend/node_modules ]; then
  (cd frontend && npm ci)
fi

# Shared-repo permission repair: chmod sweeps can strip execute bits from
# package binaries. Astro/Vite needs esbuild's native binary to be executable.
if [ -d frontend/node_modules ]; then
  find frontend/node_modules -path '*/@esbuild/*/bin/esbuild' -type f -exec chmod ug+x {} + 2>/dev/null || true
  find frontend/node_modules -path '*/esbuild/bin/esbuild' -type f -exec chmod ug+x {} + 2>/dev/null || true
fi

echo "Ready. Start with: make main"
