"""site stage

Revision ID: 0016
Revises: 0015
Create Date: 2026-11-02

Each site gets a stage: "customer", "demo" (built to show a business
before they buy) or "said_no" (kept, to try again later). Only a customer
site may go public. Existing sites are customers.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("sites", schema=None) as batch_op:
        batch_op.add_column(sa.Column("stage", sa.String(length=16), server_default="customer", nullable=False))


def downgrade() -> None:
    with op.batch_alter_table("sites", schema=None) as batch_op:
        batch_op.drop_column("stage")
