"""timezone-aware timestamps

Revision ID: 0002
Revises: 0001
Create Date: 2026-10-26

Every timestamp column becomes timezone-aware. Existing values were always
written as UTC, so Postgres reads them as UTC. SQLite has no timezone type:
UTCDateTime keeps storing naive UTC there, so nothing changes on disk.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TIMESTAMP_COLUMNS: dict[str, dict[str, bool]] = {
    # table: {column: nullable}
    "admin_users": {
        "created_at": False,
        "updated_at": False,
        "last_login_at": True,
        "signup_completed_at": True,
        "email_verified_at": True,
    },
    "admin_sessions": {"expires_at": False, "revoked_at": True, "created_at": False},
    "admin_invites": {"expires_at": False, "accepted_at": True, "revoked_at": True, "created_at": False},
    "cms_pages": {"created_at": False, "updated_at": False},
    "footer": {"created_at": False, "updated_at": False},
    "header_nav": {"created_at": False, "updated_at": False},
    "media": {"created_at": False, "updated_at": False, "deleted_at": True},
    "site_config": {"created_at": False, "updated_at": False},
    "site_profiles": {"created_at": False, "updated_at": False},
}


def upgrade() -> None:
    if op.get_bind().dialect.name == "sqlite":
        return
    for table, columns in TIMESTAMP_COLUMNS.items():
        for column, nullable in columns.items():
            op.alter_column(
                table,
                column,
                type_=sa.DateTime(timezone=True),
                existing_type=sa.DateTime(),
                existing_nullable=nullable,
                postgresql_using=f"{column} AT TIME ZONE 'UTC'",
            )


def downgrade() -> None:
    if op.get_bind().dialect.name == "sqlite":
        return
    for table, columns in TIMESTAMP_COLUMNS.items():
        for column, nullable in columns.items():
            op.alter_column(
                table,
                column,
                type_=sa.DateTime(),
                existing_type=sa.DateTime(timezone=True),
                existing_nullable=nullable,
                postgresql_using=f"{column} AT TIME ZONE 'UTC'",
            )
