"""site style guide

Revision ID: 0015
Revises: 0014
Create Date: 2026-10-28

Each site gets a style guide: its look and voice in a few plain
sentences, for the owner and for Orion's agents to keep new sections
matching. site_config_settings gets a style_guide text column, empty for
existing sites.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0015"
down_revision: str | None = "0014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("site_config_settings") as batch_op:
        batch_op.add_column(sa.Column("style_guide", sa.Text(), nullable=False, server_default=""))


def downgrade() -> None:
    with op.batch_alter_table("site_config_settings") as batch_op:
        batch_op.drop_column("style_guide")
