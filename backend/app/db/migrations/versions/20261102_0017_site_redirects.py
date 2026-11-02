"""site redirects

Revision ID: 0017
Revises: 0016
Create Date: 2026-11-02

Each site gets a list of its old website's addresses and where each page
lives now, filled when a site is imported, so old links still arrive.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

import app.db.types

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table('site_redirects',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('site_id', sa.Integer(), nullable=False),
    sa.Column('from_path', sa.String(length=500), nullable=False),
    sa.Column('to_path', sa.String(length=500), nullable=False),
    sa.Column('created_at', app.db.types.UTCDateTime(timezone=True), nullable=False),
    sa.Column('updated_at', app.db.types.UTCDateTime(timezone=True), nullable=False),
    sa.ForeignKeyConstraint(['site_id'], ['sites.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('site_id', 'from_path', name='uq_site_redirects_site_from')
    )
    with op.batch_alter_table('site_redirects', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_site_redirects_site_id'), ['site_id'], unique=False)



def downgrade() -> None:
    with op.batch_alter_table('site_redirects', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_site_redirects_site_id'))

    op.drop_table('site_redirects')
