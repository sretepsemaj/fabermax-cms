#!/usr/bin/env bash
set -euo pipefail
umask 0002

cd "$(dirname "$0")/.."

. ./scripts/load-local-env.sh

if ! command -v node >/dev/null 2>&1; then
  echo "Missing node. Run: make setup" >&2
  exit 1
fi

if [ ! -d frontend/node_modules ]; then
  echo "Missing frontend/node_modules. Run: make setup" >&2
  exit 1
fi

BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${BACKEND_PORT:-4000}"
FRONTEND_HOST="${FRONTEND_HOST:-127.0.0.1}"
FRONTEND_PORT="${FRONTEND_PORT:-3000}"

export API_PROXY_TARGET="${API_PROXY_TARGET:-http://$BACKEND_HOST:$BACKEND_PORT}"
export API_BASE_URL="${API_BASE_URL:-http://$BACKEND_HOST:$BACKEND_PORT/api/}"
export PUBLIC_API_BASE_URL="${PUBLIC_API_BASE_URL:-/api}"
export ASTRO_ALLOWED_HOSTS="${ASTRO_ALLOWED_HOSTS:-localhost,.localhost,127.0.0.1}"
export ASTRO_CHECK_ORIGIN="${ASTRO_CHECK_ORIGIN:-false}"

node - "$FRONTEND_HOST" "$FRONTEND_PORT" <<'JS'
const net = require('node:net');
const [host, portText] = process.argv.slice(2);
const port = Number(portText);
const server = net.createServer();
server.once('error', () => {
  console.error(`frontend port ${port} is already busy on ${host}. Stop the process using it or set a different FRONTEND_PORT.`);
  process.exit(1);
});
server.once('listening', () => server.close(() => process.exit(0)));
server.listen(port, host);
JS

cat <<MSG
CMS frontend dev server is starting.
Frontend: http://localhost:$FRONTEND_PORT
Backend target: $API_PROXY_TARGET

Run backend separately in another terminal:
  cd $(pwd) && make backend

For laptop access over SSH:
  ssh -N -L 3000:127.0.0.1:$FRONTEND_PORT aaron@fabermax
Then open on your laptop: http://localhost:3000

Press Ctrl+C to stop the frontend.
MSG

cd frontend
node ./node_modules/astro/astro.js dev --host "$FRONTEND_HOST" --port "$FRONTEND_PORT" --strictPort
