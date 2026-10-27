from __future__ import annotations

import os

import pytest

# Set CMS_TEST_DATABASE_URL to a Postgres database whose name ends in _test
# to run the suite against Postgres; otherwise it runs on a temporary SQLite
# file. See tests/conftest.py and `make test-postgres`.
POSTGRES_TEST_URL = (os.environ.get("CMS_TEST_DATABASE_URL") or "").strip()
ON_POSTGRES = POSTGRES_TEST_URL.startswith("postgresql")

# For tests of data migrations that only ever ran on SQLite, before the move
# to Postgres: Wendy's database was migrated on SQLite and copied to Postgres
# afterwards (app/utils/scripts/copy_to_postgres.py), and a new Postgres
# database is empty when these revisions run. Their test data is written in
# SQLite's own forms, such as 0 and 1 for booleans. Every later migration
# must pass on both databases (make test and make test-postgres).
sqlite_only = pytest.mark.skipif(ON_POSTGRES, reason="data migration that only ever ran on SQLite")
