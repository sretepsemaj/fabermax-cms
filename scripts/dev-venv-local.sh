#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -x .venv/bin/python ] || ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
  echo "Missing usable .venv. Run: sh scripts/setup-venv-local.sh" >&2
  exit 1
fi

if [ ! -d frontend/node_modules ]; then
  echo "Missing frontend/node_modules. Run: sh scripts/setup-venv-local.sh" >&2
  exit 1
fi

DATA_DIR="${DATA_DIR:-$(pwd)/backend/data/dev}"
DB_PATH="${DB_PATH:-$DATA_DIR/app.db}"
DATABASE_URL="${DATABASE_URL:-sqlite:///$DB_PATH}"
ADMIN_USERNAME="${ADMIN_USERNAME:-admin}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-password}"
BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${BACKEND_PORT:-4000}"
FRONTEND_HOST="${FRONTEND_HOST:-127.0.0.1}"
FRONTEND_PORT="${FRONTEND_PORT:-3000}"

export DATA_DIR DB_PATH DATABASE_URL ADMIN_USERNAME ADMIN_PASSWORD
export PYTHONPATH=backend
export API_PROXY_TARGET="${API_PROXY_TARGET:-http://$BACKEND_HOST:$BACKEND_PORT}"
export API_BASE_URL="${API_BASE_URL:-http://$BACKEND_HOST:$BACKEND_PORT/api/}"
export PUBLIC_API_BASE_URL="${PUBLIC_API_BASE_URL:-/api}"
export ASTRO_ALLOWED_HOSTS="${ASTRO_ALLOWED_HOSTS:-localhost,127.0.0.1}"
export ASTRO_CHECK_ORIGIN="${ASTRO_CHECK_ORIGIN:-false}"

mkdir -p "$DATA_DIR/media/media/images/thumbs" "$DATA_DIR/media/media/images/webp"

if [ "${SKIP_SEED:-false}" != "true" ]; then
  .venv/bin/python backend/app/utils/scripts/create_admin_user.py
fi

cleanup() {
  if [ -n "${BACKEND_PID:-}" ]; then kill "$BACKEND_PID" 2>/dev/null || true; fi
  if [ -n "${FRONTEND_PID:-}" ]; then kill "$FRONTEND_PID" 2>/dev/null || true; fi
}
trap cleanup INT TERM EXIT

.venv/bin/uvicorn app.main:app --host "$BACKEND_HOST" --port "$BACKEND_PORT" &
BACKEND_PID=$!

(
  cd frontend
  ./node_modules/.bin/astro dev --host "$FRONTEND_HOST" --port "$FRONTEND_PORT"
) &
FRONTEND_PID=$!

cat <<MSG

CMS dev stack is starting.
Frontend: http://localhost:$FRONTEND_PORT
Backend:  http://localhost:$BACKEND_PORT/health
Admin:    http://localhost:$FRONTEND_PORT/admin/auth
Login:    $ADMIN_USERNAME / $ADMIN_PASSWORD

For laptop access over SSH:
  ssh -N -L 3000:127.0.0.1:$FRONTEND_PORT <user>@<vps-host>
Then open on your laptop: http://localhost:3000

Press Ctrl+C to stop both servers.
MSG

wait -n "$BACKEND_PID" "$FRONTEND_PID"
