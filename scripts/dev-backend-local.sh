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

DATA_DIR="${DATA_DIR:-backend/data}"
DB_PATH="${DB_PATH:-$DATA_DIR/app.db}"

mkdir -p "$(dirname "$DB_PATH")"
mkdir -p "$DATA_DIR/media/assets/images/thumbs"
mkdir -p "$DATA_DIR/media/assets/images/webp"

PYTHONPATH=backend python3 backend/app/utils/scripts/create_admin_user.py

PYTHONPATH=backend uvicorn app.main:app --reload --port 4000
