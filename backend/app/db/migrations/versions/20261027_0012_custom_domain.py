"""custom domain

Revision ID: 0012
Revises: 0011
Create Date: 2026-10-27

A site's GitHub publish target can carry the customer's own domain, written
to the repository's CNAME file on publish. custom_domain_mx_json keeps the
domain's mail (MX) records as first seen, so the domain check can warn when
a DNS change would move the customer's email. Both are empty for existing
targets, which publish as before.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("site_publish_targets") as batch_op:
        batch_op.add_column(sa.Column("custom_domain", sa.String(length=253), nullable=True))
        batch_op.add_column(sa.Column("custom_domain_mx_json", sa.JSON(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("site_publish_targets") as batch_op:
        batch_op.drop_column("custom_domain_mx_json")
        batch_op.drop_column("custom_domain")
