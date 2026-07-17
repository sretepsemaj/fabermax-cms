from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import MEDIA_DIR
from app.schemas.export import ExportIssue, ExportRun, ExportSettings
from app.services.export.manifest import create_export_run, export_workspace_path, make_export_run_id
from app.services.export.media import copy_media_urls, iter_media_urls
from app.services.export.preflight import analyze_export_state
from app.services.export.snapshot import build_export_snapshot_db, write_export_snapshot_files


def create_static_build_placeholder_db(
    db: Session,
    *,
    settings: ExportSettings | None = None,
) -> ExportRun:
    export_settings = settings or ExportSettings()
    snapshot = build_export_snapshot_db(db)
    preflight = analyze_export_state(
        pages=list(snapshot.get("pages") or []),
        media=list(snapshot.get("media") or []),
        media_root=MEDIA_DIR,
        extra_data={
            "site_profile": snapshot.get("site_profile") or {},
            "site_config": snapshot.get("site_config") or {},
            "header_nav": snapshot.get("header_nav") or {},
            "footer": snapshot.get("footer") or {},
        },
    )
    if not preflight.ready:
        return create_export_run(
            status="preflight_failed",
            stage="preflight",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=preflight.errors,
        )

    run_id = make_export_run_id()
    workspace = export_workspace_path(run_id)
    snapshot_dir = workspace / "snapshot"
    public_root = workspace / "work" / "public"

    try:
        write_export_snapshot_files(
            snapshot=snapshot,
            snapshot_dir=snapshot_dir,
            run_id=run_id,
            settings=export_settings,
            preflight=preflight,
        )
        copy_errors = copy_media_urls(
            iter_media_urls(snapshot),
            public_root=public_root,
            media_root=MEDIA_DIR,
        )
    except Exception as exc:
        return create_export_run(
            run_id=run_id,
            status="failed",
            stage="snapshot_media_copy",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=[
                ExportIssue(
                    code="EXPORT_ARTIFACT_WRITE_FAILED",
                    severity="error",
                    message="Export snapshot or media workspace could not be written.",
                    details={"error": str(exc)},
                )
            ],
            output_path=str(workspace),
        )

    if copy_errors:
        return create_export_run(
            run_id=run_id,
            status="failed",
            stage="media_copy",
            settings=export_settings,
            warnings=preflight.warnings,
            errors=copy_errors,
            output_path=str(workspace),
        )

    return create_export_run(
        run_id=run_id,
        status="blocked",
        stage="static_build_not_implemented",
        settings=export_settings,
        warnings=[
            *preflight.warnings,
            ExportIssue(
                code="EXPORT_BUILD_NOT_IMPLEMENTED",
                severity="warning",
                message="Snapshot and media workspace were written. Static Astro export and repo shaping are not implemented yet.",
                details={
                    "snapshot_path": str(snapshot_dir),
                    "media_public_path": str(public_root / "media"),
                },
            ),
        ],
        errors=[],
        output_path=str(workspace),
    )
