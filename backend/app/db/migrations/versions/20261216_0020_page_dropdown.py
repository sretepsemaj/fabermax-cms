"""Per-page header dropdown choice, enabled for existing and new pages."""
import sqlalchemy as sa
from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("cms_pages", sa.Column("show_children_as_dropdown", sa.Boolean(), nullable=False, server_default=sa.true()))


def downgrade() -> None:
    op.drop_column("cms_pages", "show_children_as_dropdown")
