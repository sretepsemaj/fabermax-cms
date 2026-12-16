"""Picture First import gate: visitor snapshot and bounded real drawing before writes."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SiteConfig
from app.models.footer import FooterSettings
from app.schemas.export import (
    ExportPreflightResult,
    ExportPreflightSummary,
    ExportSettings,
)
from app.services.errors import DomainError
from app.services.export.picture_first import draw_picture_first
from app.services.export.snapshot import write_export_snapshot_files
from app.services.site_config._serializers import serialize_site_config
from app.services.site_config.commands import logo_media_resolver
from app.services.site_import.apply.prepared import PreparedImport, prepare_import
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.apply.visibility import (
    missing_parts,
    page_missing_parts,
    picture_parts,
    picture_route,
)
from app.services.site_import.fetch import Fetcher
from app.services.site_import.look import ProposedLook
from app.services.sites.context import active_site_id

FRONTEND = Path(__file__).resolve().parents[5] / "frontend"


def check_import(db: Session, spec: ApplySpec, fetcher: Fetcher, workspace: Path, *,
                 fresh: bool, replace: bool, look: ProposedLook | None = None) -> tuple[PreparedImport | None, list[dict], bool]:
    """Return prepared writes, all failures, and whether an operational error occurred."""
    prepared = None
    operational = False
    try:
        proposed = look.snapshot(db) if look else None
        prepared = prepare_import(db, spec, fetcher, fresh=fresh, replace=replace,
                                  site_name=proposed["site_config"]["identity"]["site_name"] if proposed else None)
        site_id = active_site_id(db)
        cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site_id))
        if cfg is None:
            raise ValueError("Picture First site settings are missing")
        footer = db.scalar(select(FooterSettings).where(FooterSettings.site_id == site_id))
        resolve_logo = logo_media_resolver(db)
        removed_keys = prepared.removed_media_keys
        snapshot = {
            "site_config": serialize_site_config(cfg, logo_media_resolver=lambda key:
                                                 None if key in removed_keys else resolve_logo(key)).model_dump(mode="json"),
            "footer": {"show_site_name": footer.show_site_name if footer else True},
            "pages": prepared.snapshot_pages, "media": prepared.snapshot_media,
        }
        if proposed:
            snapshot.update(proposed)
        snapshot["site_config"]["seo_defaults"] = prepared.seo_defaults
        directory = workspace / "picture-first-snapshot"
        write_export_snapshot_files(snapshot=snapshot, snapshot_dir=directory, run_id=workspace.name,
                                    settings=ExportSettings(public_site_url="https://import.invalid"),
                                    preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()))
        drawing_issues, routes = draw_picture_first(frontend=FRONTEND, snapshot_dir=directory)
        issues = [issue.model_dump() for issue in drawing_issues] + prepared.issues
        failed = {issue.location for issue in drawing_issues}
        pages = {page["path"]: page for page in prepared.snapshot_pages}
        required = {path for path, page in pages.items() if page["published"]}
        required.update(route for item in prepared.snapshot_media if (route := picture_route(item)) and route not in pages)
        for path in sorted(required - routes.keys() - failed):
            issues.append({"location": path, "message": "The checker returned no drawn HTML for this page.",
                           "details": {"part": "page"}})
            operational = True
        for path, fields in prepared.expected.items():
            if path in routes:
                issues.extend(page_missing_parts(path, fields["content"], routes[path]))
                if fields["template"] != "home":
                    issues.extend(missing_parts(path, {"title": fields["title"]}, routes[path]))
                page = next(p for p in spec.pages if p.path == path)
                menu_not_moved = any(r["page"] == page.source_path and r["reason"].startswith("menu place not moved:")
                                     for r in spec.not_moved)
                if fields.get("nav_label") and not menu_not_moved:
                    issues.extend(missing_parts(path, {"nav_label": fields["nav_label"]}, routes[path],
                                                details={"part": "menu label"}))
        for row, _ in prepared.images.values():
            item = next(item for item in prepared.snapshot_media if item["file_path"] == row.file_path)
            route = picture_route(item)
            if route and route not in pages and route in routes:
                issues.extend(missing_parts(route, picture_parts(item), routes[route], details={"part": "picture"}))
            # Gallery pictures belong on their gallery, not merely somewhere in
            # the site. Section photos are checked with their resolved values above.
            if route:
                gallery = f'/{item["collection"]}/{item["category"]}'
                if gallery not in pages:
                    gallery = f'/{item["collection"]}'
                if gallery in routes:
                    issues.extend(missing_parts(gallery, {"image": {"source": "path", "path": row.file_path}},
                                                routes[gallery], details={"part": row.title or "gallery picture"}))
    except (OSError, ValueError, TypeError, RuntimeError, subprocess.SubprocessError, HTTPException, DomainError) as exc:
        operational = True
        message = str(exc.detail) if isinstance(exc, HTTPException) else str(exc)
        issues = [{"location": "/", "message": f"Picture First check could not finish: {message}",
                   "details": {"part": "checker or asset preparation"}}]
    save_check_report(workspace, issues)
    return prepared, issues, operational


def save_check_report(workspace: Path, issues: list[dict]) -> None:
    (workspace / "picture-first-check.json").write_text(
        json.dumps({"issues": issues}, indent=2) + "\n", encoding="utf-8")
