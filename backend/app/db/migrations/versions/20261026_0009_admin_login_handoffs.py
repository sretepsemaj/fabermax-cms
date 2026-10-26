"""admin login handoffs

Revision ID: 0009
Revises: 0008
Create Date: 2026-10-26

Tenancy plan Phase 6 (decision D10): single-use codes that carry a login
from cms.fabermax.com to a site's own address, <slug>.cms.fabermax.com,
where the code is exchanged for a session cookie that only that address
receives. No existing rows change.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "admin_login_handoffs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("site_id", sa.Integer(), nullable=False),
        sa.Column("code_hash", sa.String(length=255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["admin_users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("admin_login_handoffs") as batch_op:
        batch_op.create_index("ix_admin_login_handoffs_code_hash", ["code_hash"], unique=True)
        batch_op.create_index("ix_admin_login_handoffs_site_id", ["site_id"], unique=False)
        batch_op.create_index("ix_admin_login_handoffs_user_id", ["user_id"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("admin_login_handoffs") as batch_op:
        batch_op.drop_index("ix_admin_login_handoffs_user_id")
        batch_op.drop_index("ix_admin_login_handoffs_site_id")
        batch_op.drop_index("ix_admin_login_handoffs_code_hash")
    op.drop_table("admin_login_handoffs")
