"""media schema cleanup

Revision ID: 0003
Revises: 0002
Create Date: 2026-10-26

- `tags_json` and `materials_json` become JSON columns. Values that are not a
  JSON list of strings (the old reader silently showed them as empty lists)
  are rewritten as clean lists first, so the Postgres cast cannot fail.
- `detail_display_preset` moves out of `metadata_json` into its own column.
  Values the old reader would have shown as "square" are stored as "square".
- `metadata_json` (it held only the preset), `caption`, `sku`,
  `duration_seconds` and `preview_path` are dropped: nothing wrote or read them.
- Uploads used to store the literal "general" when no collection or category
  was given. It becomes NULL, except on items that are published and not
  deleted, whose public URL `/{collection}/{category}/{slug}` it is part of.

Downgrade restores the dropped columns (empty) and `metadata_json` from the
preset column. Collections and categories cleared from "general" stay NULL,
which the old code also handled.
"""

from __future__ import annotations

import json
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DETAIL_DISPLAY_PRESETS = ("vertical", "horizontal", "square")
DEFAULT_DETAIL_DISPLAY_PRESET = "square"

media = sa.table(
    "media",
    sa.column("id", sa.Integer()),
    sa.column("status", sa.String()),
    sa.column("is_deleted", sa.Boolean()),
    sa.column("collection", sa.String()),
    sa.column("category", sa.String()),
    sa.column("tags_json", sa.Text()),
    sa.column("materials_json", sa.Text()),
    sa.column("metadata_json", sa.Text()),
    sa.column("caption", sa.Text()),
    sa.column("detail_display_preset", sa.String()),
)


def _string_list(raw: str | None) -> list[str]:
    try:
        value = json.loads(raw or "[]")
    except (TypeError, ValueError):
        return []
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if item is not None and str(item).strip()]


def _detail_display_preset(raw_metadata: str | None) -> str:
    try:
        metadata = json.loads(raw_metadata or "{}")
    except (TypeError, ValueError):
        metadata = {}
    value = metadata.get("detail_display_preset") if isinstance(metadata, dict) else None
    normalized = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    return normalized if normalized in DETAIL_DISPLAY_PRESETS else DEFAULT_DETAIL_DISPLAY_PRESET


def _clear_general(column_name: str) -> None:
    column = media.c[column_name]
    is_public = sa.and_(media.c.status == "published", media.c.is_deleted.is_(sa.false()))
    op.execute(
        media.update()
        .where(column == "general", sa.not_(is_public))
        .values({column_name: None})
    )


def upgrade() -> None:
    with op.batch_alter_table("media", schema=None) as batch_op:
        batch_op.add_column(sa.Column("detail_display_preset", sa.String(length=16), nullable=True))

    connection = op.get_bind()
    rows = connection.execute(
        sa.select(media.c.id, media.c.tags_json, media.c.materials_json, media.c.metadata_json)
    ).all()
    for row in rows:
        connection.execute(
            media.update()
            .where(media.c.id == row.id)
            .values(
                tags_json=json.dumps(_string_list(row.tags_json), ensure_ascii=False),
                materials_json=json.dumps(_string_list(row.materials_json), ensure_ascii=False),
                detail_display_preset=_detail_display_preset(row.metadata_json),
            )
        )

    _clear_general("collection")
    _clear_general("category")

    with op.batch_alter_table("media", schema=None) as batch_op:
        batch_op.alter_column(
            "detail_display_preset",
            existing_type=sa.String(length=16),
            nullable=False,
        )
        batch_op.alter_column(
            "tags_json",
            existing_type=sa.Text(),
            type_=sa.JSON(),
            existing_nullable=False,
            postgresql_using="tags_json::json",
        )
        batch_op.alter_column(
            "materials_json",
            existing_type=sa.Text(),
            type_=sa.JSON(),
            existing_nullable=False,
            postgresql_using="materials_json::json",
        )
        batch_op.drop_column("preview_path")
        batch_op.drop_column("sku")
        batch_op.drop_column("duration_seconds")
        batch_op.drop_column("caption")
        batch_op.drop_column("metadata_json")


def downgrade() -> None:
    with op.batch_alter_table("media", schema=None) as batch_op:
        batch_op.add_column(sa.Column("metadata_json", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("caption", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("duration_seconds", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("sku", sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column("preview_path", sa.Text(), nullable=True))
        batch_op.alter_column(
            "materials_json",
            existing_type=sa.JSON(),
            type_=sa.Text(),
            existing_nullable=False,
            postgresql_using="materials_json::text",
        )
        batch_op.alter_column(
            "tags_json",
            existing_type=sa.JSON(),
            type_=sa.Text(),
            existing_nullable=False,
            postgresql_using="tags_json::text",
        )

    connection = op.get_bind()
    rows = connection.execute(sa.select(media.c.id, media.c.detail_display_preset)).all()
    for row in rows:
        connection.execute(
            media.update()
            .where(media.c.id == row.id)
            .values(
                metadata_json=json.dumps({"detail_display_preset": row.detail_display_preset}),
                caption="",
            )
        )

    with op.batch_alter_table("media", schema=None) as batch_op:
        batch_op.alter_column("metadata_json", existing_type=sa.Text(), nullable=False)
        batch_op.alter_column("caption", existing_type=sa.Text(), nullable=False)
        batch_op.drop_column("detail_display_preset")
