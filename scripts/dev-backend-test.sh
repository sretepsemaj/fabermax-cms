#!/usr/bin/env sh
set -eu
umask 0002

cd "$(dirname "$0")/.."

. ./scripts/load-local-env.sh

TEST_DATA_DIR="$(pwd)/backend/data/test"
TEST_DB_PATH="$TEST_DATA_DIR/test.db"
TEST_PORT="${TEST_PORT:-4010}"

PYTHONPATH=backend python3 backend/tests/scripts/prepare_test_db.py --reset

echo "Starting backend test server"
echo "DATA_DIR=$TEST_DATA_DIR"
echo "DB_PATH=$TEST_DB_PATH"
echo "DATABASE_URL=sqlite:///$TEST_DB_PATH"
echo "PORT=$TEST_PORT"

DATA_DIR="$TEST_DATA_DIR" \
DB_PATH="$TEST_DB_PATH" \
DATABASE_URL="sqlite:///$TEST_DB_PATH" \
ADMIN_USERNAME="${ADMIN_USERNAME:-admin}" \
ADMIN_PASSWORD="${ADMIN_PASSWORD:-test-password}" \
PYTHONPATH=backend \
uvicorn app.main:app --reload --port "$TEST_PORT"
