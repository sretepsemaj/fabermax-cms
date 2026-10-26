from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.export import ExportIssue, ExportSettings
from app.services.export.manifest import (
    EXPORT_ROOT,
    create_export_run,
    export_workspace_path,
    get_export_run,
    latest_export_run,
    list_export_runs,
)
from app.services.sites.commands import create_site
from app.services.sites.context import use_site


def test_each_site_sees_only_its_own_export_history(db: Session) -> None:
    wendy = create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")

    with use_site(wendy.id):
        wendy_run = create_export_run(db, status="created", stage="test")
    with use_site(other.id):
        other_run = create_export_run(db, status="created", stage="test")

    with use_site(wendy.id):
        assert [run.id for run in list_export_runs(db)] == [wendy_run.id]
        assert get_export_run(db, other_run.id) is None
    with use_site(other.id):
        assert latest_export_run(db) is not None
        assert latest_export_run(db).id == other_run.id  # type: ignore[union-attr]


def test_build_workspace_is_in_the_sites_own_folder(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")

    with use_site(site.id):
        path = export_workspace_path(db, "export-1")

    assert path == EXPORT_ROOT / "sites" / site.public_id / "export-1"


def test_run_round_trips_with_settings_and_issues(db: Session) -> None:
    create_site(db, name="Studio")
    created = create_export_run(
        db,
        status="failed",
        stage="static_export_build",
        settings=ExportSettings(public_site_url="https://example.test", base_path="/studio"),
        errors=[ExportIssue(code="EXPORT_STATIC_BUILD_FAILED", severity="error", message="Build failed")],
        output_path="/data/exports/sites/x/export-1",
    )

    restored = get_export_run(db, created.id)

    assert restored is not None
    assert restored.model_dump(mode="json") == created.model_dump(mode="json")
