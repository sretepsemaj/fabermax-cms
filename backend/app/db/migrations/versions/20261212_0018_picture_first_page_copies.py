"""Keep the last successful Picture First document per site/address."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0018"
down_revision = "ffab382f2adb"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "picture_first_page_copies",
        sa.Column("site_id", sa.Integer(), sa.ForeignKey("sites.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("path", sa.Text(), primary_key=True),
        sa.Column("html", sa.Text(), nullable=False),
        sa.Column("html_sha256", sa.String(64), nullable=False),
        sa.Column("drawn_at", sa.DateTime(timezone=True), nullable=False),
    )
    # Existing SQLite connections do not enable foreign_keys. Enforce this new
    # table's cascade without changing unrelated legacy tables' delete behavior.
    if op.get_bind().dialect.name == "sqlite":
        op.execute("""CREATE TRIGGER picture_first_copies_site_delete
            AFTER DELETE ON sites BEGIN
            DELETE FROM picture_first_page_copies WHERE site_id = OLD.id;
            END""")


def downgrade() -> None:
    if op.get_bind().dialect.name == "sqlite":
        op.execute("DROP TRIGGER picture_first_copies_site_delete")
    op.drop_table("picture_first_page_copies")
