"""invite sites

Revision ID: 0010
Revises: 0009
Create Date: 2026-10-26

Tenancy plan Phase 6: signup is by invite, and an invite now says what the
new account gets: a new site with admin_invites.site_name, owned by the
account, or a role (site_role) on an existing site (site_id). Existing
invites keep neither and behave as before.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("admin_invites") as batch_op:
        batch_op.add_column(sa.Column("site_name", sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column("site_id", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("site_role", sa.String(length=32), nullable=True))
        batch_op.create_index("ix_admin_invites_site_id", ["site_id"], unique=False)
        batch_op.create_foreign_key(
            "fk_admin_invites_site_id", "sites", ["site_id"], ["id"], ondelete="CASCADE"
        )


def downgrade() -> None:
    with op.batch_alter_table("admin_invites") as batch_op:
        batch_op.drop_constraint("fk_admin_invites_site_id", type_="foreignkey")
        batch_op.drop_index("ix_admin_invites_site_id")
        batch_op.drop_column("site_role")
        batch_op.drop_column("site_id")
        batch_op.drop_column("site_name")
