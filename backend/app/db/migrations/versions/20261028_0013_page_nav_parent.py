"""page nav parent

Revision ID: 0013
Revises: 0012
Create Date: 2026-10-28

A page can sit under another page in the menu, one level deep, such as
Jewelry ▸ Earrings. cms_pages gets nav_parent_id, pointing at the parent
page; deleting the parent moves its pages back to the top level. Existing
pages have none and stay where they are in the menu.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("cms_pages") as batch_op:
        batch_op.add_column(sa.Column("nav_parent_id", sa.Integer(), nullable=True))
        batch_op.create_index("ix_cms_pages_nav_parent_id", ["nav_parent_id"], unique=False)
        batch_op.create_foreign_key(
            "fk_cms_pages_nav_parent_id_cms_pages", "cms_pages", ["nav_parent_id"], ["id"], ondelete="SET NULL"
        )


def downgrade() -> None:
    with op.batch_alter_table("cms_pages") as batch_op:
        batch_op.drop_constraint("fk_cms_pages_nav_parent_id_cms_pages", type_="foreignkey")
        batch_op.drop_index("ix_cms_pages_nav_parent_id")
        batch_op.drop_column("nav_parent_id")
