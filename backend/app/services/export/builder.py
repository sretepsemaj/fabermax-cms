from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.export import ExportIssue, ExportRun, ExportSettings
from app.services.export.manifest import create_export_run
from app.services.export.preflight import run_export_preflight_db


def create_static_build_placeholder_db(
    db: Session,
    *,
    settings: ExportSettings | None = None,
) -> ExportRun:
    preflight = run_export_preflight_db(db)
    if not preflight.ready:
        return create_export_run(
            status="preflight_failed",
            stage="preflight",
            settings=settings,
            warnings=preflight.warnings,
            errors=preflight.errors,
        )

    return create_export_run(
        status="blocked",
        stage="static_build_not_implemented",
        settings=settings,
        warnings=[
            *preflight.warnings,
            ExportIssue(
                code="EXPORT_BUILD_NOT_IMPLEMENTED",
                severity="warning",
                message="Static Astro export and repo shaping are not implemented in this pass.",
            ),
        ],
        errors=[],
    )
