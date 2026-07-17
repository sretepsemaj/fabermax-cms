from __future__ import annotations

from app.schemas.export import ExportStatus
from app.services.export.manifest import latest_export_run
from app.services.export.preflight import run_export_preflight_db
from sqlalchemy.orm import Session


def get_export_status_db(db: Session) -> ExportStatus:
    return ExportStatus(
        preflight=run_export_preflight_db(db),
        latest_run=latest_export_run(),
    )


__all__ = ["get_export_status_db", "run_export_preflight_db"]
