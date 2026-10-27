from __future__ import annotations

import uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import DATA_DIR
from app.models import ExportRunRecord
from app.schemas.export import ExportIssue, ExportRun, ExportRunStatus, ExportSettings
from app.services.sites.context import active_site, active_site_id
from app.utils.time import utc_now

# Build workspaces live in exports/sites/<public_id>/<run_id>. Runs from before
# per-site folders keep their original exports/<run_id> path.
EXPORT_ROOT = DATA_DIR / "exports"


def make_export_run_id() -> str:
    return f"export-{utc_now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"


def export_workspace_path(db: Session, run_id: str) -> Path:
    return EXPORT_ROOT / "sites" / active_site(db).public_id / run_id


def list_export_runs(db: Session, limit: int = 20) -> list[ExportRun]:
    rows = db.execute(
        select(ExportRunRecord)
        .where(ExportRunRecord.site_id == active_site_id(db))
        .order_by(ExportRunRecord.created_at.desc())
        .limit(limit)
    ).scalars()
    return [_to_schema(row) for row in rows]


def get_export_run(db: Session, run_id: str) -> ExportRun | None:
    row = db.execute(
        select(ExportRunRecord).where(
            ExportRunRecord.site_id == active_site_id(db), ExportRunRecord.id == run_id
        )
    ).scalar_one_or_none()
    return _to_schema(row) if row is not None else None


def latest_export_run(db: Session) -> ExportRun | None:
    runs = list_export_runs(db, limit=1)
    return runs[0] if runs else None


def create_export_run(
    db: Session,
    *,
    status: ExportRunStatus,
    stage: str,
    settings: ExportSettings | None = None,
    warnings: list[ExportIssue] | None = None,
    errors: list[ExportIssue] | None = None,
    output_path: str | None = None,
    run_id: str | None = None,
) -> ExportRun:
    run = ExportRun(
        id=run_id or make_export_run_id(),
        created_at=utc_now(),
        status=status,
        stage=stage,
        settings=settings or ExportSettings(),
        warnings=warnings or [],
        errors=errors or [],
        output_path=output_path,
    )
    append_export_run(db, run)
    return run


def append_export_run(db: Session, run: ExportRun) -> None:
    data = run.model_dump(mode="json")
    db.add(
        ExportRunRecord(
            id=run.id,
            site_id=active_site_id(db),
            created_at=run.created_at,
            status=run.status,
            stage=run.stage,
            settings_json=data["settings"],
            warnings_json=data["warnings"],
            errors_json=data["errors"],
            output_path=run.output_path,
        )
    )
    db.commit()


def _to_schema(row: ExportRunRecord) -> ExportRun:
    return ExportRun.model_validate(
        {
            "id": row.id,
            "created_at": row.created_at,
            "status": row.status,
            "stage": row.stage,
            "settings": row.settings_json,
            "warnings": row.warnings_json,
            "errors": row.errors_json,
            "output_path": row.output_path,
        }
    )
