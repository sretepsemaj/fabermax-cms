"""Track generated recipe leaves without guessing ownership of existing pages."""
import sqlalchemy as sa
from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("cms_pages", sa.Column("recipe_gallery_origin", sa.JSON(none_as_null=True), nullable=True))


def downgrade() -> None:
    op.drop_column("cms_pages", "recipe_gallery_origin")
