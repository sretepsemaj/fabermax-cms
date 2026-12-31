"""One extra header link of the site's own (DES-HDR-3); empty for every existing site."""
import sqlalchemy as sa
from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("header_nav_settings", sa.Column("extra_link_label", sa.String(40), nullable=False, server_default=""))
    op.add_column("header_nav_settings", sa.Column("extra_link_href", sa.String(500), nullable=False, server_default=""))


def downgrade() -> None:
    op.drop_column("header_nav_settings", "extra_link_href")
    op.drop_column("header_nav_settings", "extra_link_label")
