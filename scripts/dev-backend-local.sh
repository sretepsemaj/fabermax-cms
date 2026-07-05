#!/usr/bin/env sh
set -eu
umask 0002

cd "$(dirname "$0")/.."

if [ ! -f .env.local ]; then
  echo "Missing .env.local. Copy .env.local.example to .env.local first." >&2
  exit 1
fi

if [ ! -f .env.keys ]; then
  echo "Missing .env.keys. Copy .env.keys.example to .env.keys first." >&2
  exit 1
fi

. ./scripts/load-local-env.sh

DATA_DIR="${DATA_DIR:-backend/data}"
DB_PATH="${DB_PATH:-$DATA_DIR/app.db}"
DATABASE_URL="${DATABASE_URL:-sqlite:///$DB_PATH}"
BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${BACKEND_PORT:-4000}"

export DATA_DIR DB_PATH DATABASE_URL
export PYTHONPATH=backend

mkdir -p "$(dirname "$DB_PATH")"
mkdir -p "$DATA_DIR/media/media/images/thumbs"
mkdir -p "$DATA_DIR/media/media/images/webp"

.venv/bin/python backend/app/utils/scripts/create_admin_user.py

.venv/bin/python -m uvicorn app.main:app --reload --host "$BACKEND_HOST" --port "$BACKEND_PORT"
