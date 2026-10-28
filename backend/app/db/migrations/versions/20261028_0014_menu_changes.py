"""menu changes

Revision ID: 0014
Revises: 0013
Create Date: 2026-10-28

The admin's Menu card changes a site's menu through a few operations
(group, ungroup, move, show or hide, rename). menu_changes records each
one, with every page's place in the menu before it, so "Undo" can put the
whole menu back in one step. No existing rows change.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "menu_changes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("before_json", sa.JSON(), nullable=False),
        sa.Column("created_page_id", sa.Integer(), nullable=True),
        sa.Column("site_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_menu_changes_site_id", "menu_changes", ["site_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_menu_changes_site_id", table_name="menu_changes")
    op.drop_table("menu_changes")
