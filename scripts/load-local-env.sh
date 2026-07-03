# Load local backend configuration and secrets for host development.
# This file is intended to be sourced by starter scripts; it must not print values.

if [ -f ./.env.local ]; then
  set -a
  . ./.env.local
  set +a
fi

if [ -f ./.env.keys ]; then
  set -a
  . ./.env.keys
  set +a
fi
