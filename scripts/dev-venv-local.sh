#!/usr/bin/env bash
set -euo pipefail
umask 0002

cd "$(dirname "$0")/.."

. ./scripts/load-local-env.sh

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

check_port_available() {
  local host="$1"
  local port="$2"
  local name="$3"
  .venv/bin/python - "$host" "$port" "$name" <<'PY'
import socket
import sys

host, port, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind((host, port))
    except OSError:
        print(f"{name} port {port} is already busy on {host}. Stop the process using it or set a different {name.upper()}_PORT.", file=sys.stderr)
        raise SystemExit(1)
PY
}

check_port_available "$BACKEND_HOST" "$BACKEND_PORT" "backend"
check_port_available "$FRONTEND_HOST" "$FRONTEND_PORT" "frontend"

if [ "${SKIP_SEED:-false}" != "true" ]; then
  .venv/bin/python backend/app/utils/scripts/create_admin_user.py
fi

cleanup() {
  if [ -n "${BACKEND_PID:-}" ]; then kill "$BACKEND_PID" 2>/dev/null || true; fi
  if [ -n "${FRONTEND_PID:-}" ]; then kill "$FRONTEND_PID" 2>/dev/null || true; fi
}
trap cleanup INT TERM EXIT

.venv/bin/python -m uvicorn app.main:app --host "$BACKEND_HOST" --port "$BACKEND_PORT" &
BACKEND_PID=$!

(
  cd frontend
  node ./node_modules/astro/astro.js dev --host "$FRONTEND_HOST" --port "$FRONTEND_PORT" --strictPort
) &
FRONTEND_PID=$!

cat <<MSG

CMS dev stack is starting.
Frontend: http://localhost:$FRONTEND_PORT
Backend:  http://localhost:$BACKEND_PORT/health
Admin:    http://localhost:$FRONTEND_PORT/admin/auth
Login:    $ADMIN_USERNAME / <password from .env.keys or .env.local>

For laptop access over SSH:
  ssh -N -L 3000:127.0.0.1:$FRONTEND_PORT aaron@fabermax
Then open on your laptop: http://localhost:3000

Press Ctrl+C to stop both servers.
MSG

wait -n "$BACKEND_PID" "$FRONTEND_PID"
