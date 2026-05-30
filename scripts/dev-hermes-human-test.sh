#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."

ORION_MODEL_ENABLED_WAS_SET="${ORION_MODEL_ENABLED+x}"
ORION_MODEL_ENABLED_INITIAL="${ORION_MODEL_ENABLED:-}"

if [ -f ./.env.vps-dev ]; then
  set -a
  . ./.env.vps-dev
  set +a
fi

if [ -f ./.env.keys ]; then
  set -a
  . ./.env.keys
  set +a
fi

if [ -n "$ORION_MODEL_ENABLED_WAS_SET" ]; then
  export ORION_MODEL_ENABLED="$ORION_MODEL_ENABLED_INITIAL"
elif [ -n "${OPENAI_API_KEY:-}" ]; then
  export ORION_MODEL_ENABLED=true
else
  export ORION_MODEL_ENABLED=false
fi

cat <<MSG
Starting Hermes human-test site.

Open:
  http://localhost:${HERMES_HTTP_PORT:-4080}

Admin login:
  username: ${ADMIN_USERNAME:-admin}
  password: ${ADMIN_PASSWORD:-test-password}

This uses an isolated Docker volume for backend data, so Hermes can click,
type, save, break things, and repeat without touching production data.

Orion model enabled:
  ${ORION_MODEL_ENABLED}
MSG

docker compose -f docker-compose.hermes.yml up --build
