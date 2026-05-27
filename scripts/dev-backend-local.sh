#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."

if [ ! -f .env.local ]; then
  echo "Missing .env.local. Copy .env.local.example to .env.local first." >&2
  exit 1
fi

if [ ! -f .env.keys ]; then
  echo "Missing .env.keys. Copy .env.keys.example to .env.keys first." >&2
  exit 1
fi

set -a
. ./.env.local
. ./.env.keys
set +a

PYTHONPATH=backend uvicorn app.main:app --reload --port "${API_PORT:-4000}"
