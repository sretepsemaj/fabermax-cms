"""linked sign-ins

Revision ID: 0011
Revises: 0010
Create Date: 2026-10-27

Logging out ends every session from the same sign-in: the one on the app's
address and the ones on site addresses it handed off to. admin_sessions and
admin_login_handoffs get a login_id that links them. Existing sessions keep
none, so logging out of one of those ends only that session.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("admin_sessions") as batch_op:
        batch_op.add_column(sa.Column("login_id", sa.String(length=64), nullable=True))
        batch_op.create_index("ix_admin_sessions_login_id", ["login_id"], unique=False)
    with op.batch_alter_table("admin_login_handoffs") as batch_op:
        batch_op.add_column(sa.Column("login_id", sa.String(length=64), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("admin_login_handoffs") as batch_op:
        batch_op.drop_column("login_id")
    with op.batch_alter_table("admin_sessions") as batch_op:
        batch_op.drop_index("ix_admin_sessions_login_id")
        batch_op.drop_column("login_id")
