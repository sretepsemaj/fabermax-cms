#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."

cat <<MSG
Starting Hermes human-test site.

Open:
  http://localhost:${HERMES_HTTP_PORT:-4080}

Admin login:
  username: ${ADMIN_USERNAME:-admin}
  password: ${ADMIN_PASSWORD:-test-password}

This uses an isolated Docker volume for backend data, so Hermes can click,
type, save, break things, and repeat without touching production data.
MSG

docker compose -f docker-compose.hermes.yml up --build
