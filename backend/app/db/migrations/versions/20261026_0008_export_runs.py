"""export runs table

Revision ID: 0008
Revises: 0007
Create Date: 2026-10-26

Tenancy plan Phase 4b, exports (owner decision 6): export run history moves
from one shared <data>/exports/runs.json, rewritten without a lock, to an
export_runs table with a site_id.

The upgrade imports runs.json as site 1's history when site 1 exists. A file
that cannot be read or parsed is left untouched and skipped; a record that is
missing required fields is skipped. Both are logged. runs.json itself is kept
as a backup and no longer read. Build workspaces stay where they are; each run
records its absolute output path.

Downgrade merges site 1's runs back into runs.json (records already in the
file are kept), then drops the table.
"""

from __future__ import annotations

import json
import logging
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

import sqlalchemy as sa
from alembic import op

from app.core.config import DATA_DIR

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

logger = logging.getLogger("alembic.runtime.migration")

ORIGINAL_SITE_ID = 1
RUNS_PATH = DATA_DIR / "exports" / "runs.json"

export_runs = sa.table(
    "export_runs",
    sa.column("id", sa.String()),
    sa.column("site_id", sa.Integer()),
    sa.column("created_at", sa.DateTime()),
    sa.column("status", sa.String()),
    sa.column("stage", sa.String()),
    sa.column("settings_json", sa.JSON()),
    sa.column("warnings_json", sa.JSON()),
    sa.column("errors_json", sa.JSON()),
    sa.column("output_path", sa.Text()),
)


def _read_runs_file() -> list[Any] | None:
    try:
        data = json.loads(RUNS_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        logger.warning("Export history %s could not be read (%s); it was left untouched and not imported", RUNS_PATH, exc)
        return None
    if not isinstance(data, list):
        logger.warning("Export history %s is not a list; it was left untouched and not imported", RUNS_PATH)
        return None
    return data


def _utc_naive(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    parsed = parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed.astimezone(UTC)
    return parsed.replace(tzinfo=None)


def _site_1_exists(conn: sa.Connection) -> bool:
    return conn.execute(sa.text("select 1 from sites where id = :id"), {"id": ORIGINAL_SITE_ID}).first() is not None


def upgrade() -> None:
    op.create_table(
        "export_runs",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("stage", sa.String(length=64), nullable=False),
        sa.Column("settings_json", sa.JSON(), nullable=False),
        sa.Column("warnings_json", sa.JSON(), nullable=False),
        sa.Column("errors_json", sa.JSON(), nullable=False),
        sa.Column("output_path", sa.Text(), nullable=True),
        sa.Column("site_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], name="fk_export_runs_site_id", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("export_runs") as batch_op:
        batch_op.create_index("ix_export_runs_created_at", ["created_at"], unique=False)
        batch_op.create_index("ix_export_runs_site_id", ["site_id"], unique=False)

    conn = op.get_bind()
    if not _site_1_exists(conn):
        return
    rows = _read_runs_file()
    if not rows:
        return

    imported, skipped = 0, 0
    for row in rows:
        try:
            record = {
                "id": str(row["id"]),
                "site_id": ORIGINAL_SITE_ID,
                "created_at": _utc_naive(str(row["created_at"])),
                "status": str(row["status"]),
                "stage": str(row["stage"]),
                "settings_json": row.get("settings") or {},
                "warnings_json": row.get("warnings") or [],
                "errors_json": row.get("errors") or [],
                "output_path": row.get("output_path"),
            }
        except (KeyError, TypeError, ValueError, AttributeError):
            skipped += 1
            continue
        conn.execute(export_runs.insert().values(**record))
        imported += 1
    logger.info("Imported %s export runs from %s as site 1's history; skipped %s; the file is kept", imported, RUNS_PATH, skipped)


def downgrade() -> None:
    conn = op.get_bind()
    rows = conn.execute(
        sa.select(export_runs).where(export_runs.c.site_id == ORIGINAL_SITE_ID).order_by(export_runs.c.created_at)
    ).mappings().all()
    if rows:
        existing = _read_runs_file()
        if existing is None:
            raise RuntimeError(f"Cannot merge export history back into unreadable {RUNS_PATH}")
        known = {str(item.get("id")) for item in existing if isinstance(item, dict)}
        for row in rows:
            if row["id"] in known:
                continue
            created_at = row["created_at"]
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)
            existing.append({
                "id": row["id"],
                "created_at": created_at.replace(tzinfo=UTC).isoformat().replace("+00:00", "Z"),
                "status": row["status"],
                "stage": row["stage"],
                "settings": row["settings_json"],
                "warnings": row["warnings_json"],
                "errors": row["errors_json"],
                "output_path": row["output_path"],
            })
        RUNS_PATH.parent.mkdir(parents=True, exist_ok=True)
        RUNS_PATH.write_text(json.dumps(existing, indent=2, sort_keys=True), encoding="utf-8")

    with op.batch_alter_table("export_runs") as batch_op:
        batch_op.drop_index("ix_export_runs_site_id")
        batch_op.drop_index("ix_export_runs_created_at")
    op.drop_table("export_runs")
