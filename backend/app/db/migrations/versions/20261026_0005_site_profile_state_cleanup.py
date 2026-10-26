"""site profile state cleanup

Revision ID: 0005
Revises: 0002
Create Date: 2026-10-26

Site profiles kept two state fields, `status` (free text) and `is_active`.
Only `status` stays, limited to "active" and "draft" (schema audit C17/C18,
owner decision 8). A profile with is_active = false becomes "draft"; any
other status outside the two values becomes "active". Then `is_active` is
dropped.

Downgrade restores `is_active` from the status ("draft" -> false). It cannot
recover a status other than "active" or "draft" that the upgrade replaced.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

logger = logging.getLogger("alembic.runtime.migration")

site_profiles = sa.table(
    "site_profiles",
    sa.column("status", sa.String),
    sa.column("is_active", sa.Boolean),
)


def upgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("site_profiles")}
    if "is_active" not in columns:
        # A pre-Alembic database whose site_profiles table was created by
        # app.db.legacy from the current models never had the column.
        return

    inactive = bind.execute(
        sa.update(site_profiles)
        .where(site_profiles.c.is_active.is_(sa.false()))
        .values(status="draft")
    ).rowcount
    unknown = bind.execute(
        sa.update(site_profiles)
        .where(
            sa.or_(
                site_profiles.c.status.is_(None),
                site_profiles.c.status.not_in(["active", "draft"]),
            )
        )
        .values(status="active")
    ).rowcount
    if inactive or unknown:
        logger.info(
            "site_profiles: %s inactive row(s) set to draft, %s unknown status(es) set to active",
            inactive,
            unknown,
        )

    with op.batch_alter_table("site_profiles", schema=None) as batch_op:
        batch_op.drop_column("is_active")


def downgrade() -> None:
    with op.batch_alter_table("site_profiles", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true())
        )

    op.get_bind().execute(
        sa.update(site_profiles)
        .where(site_profiles.c.status == "draft")
        .values(is_active=False)
    )
    # The default only filled existing rows; revision 0001 has none.
    with op.batch_alter_table("site_profiles", schema=None) as batch_op:
        batch_op.alter_column("is_active", existing_type=sa.Boolean(), server_default=None)
