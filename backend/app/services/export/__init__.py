from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.export import ExportStatus
from app.services.export.connection import get_repo_connection_status
from app.services.export.manifest import latest_export_run
from app.services.export.preflight import run_export_preflight_db
from app.services.export.targets import get_publish_target


def get_export_status_db(db: Session) -> ExportStatus:
    return ExportStatus(
        preflight=run_export_preflight_db(db),
        latest_run=latest_export_run(db),
        repo_connection=get_repo_connection_status(get_publish_target(db)),
    )


__all__ = ["get_export_status_db", "run_export_preflight_db"]
