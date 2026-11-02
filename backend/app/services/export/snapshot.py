from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic_core import to_jsonable_python
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.schemas.export import ExportPreflightResult, ExportSettings
from app.services.cms_pages._serializers import serialize_page_row
from app.services.footer.queries import get_footer
from app.services.header_nav.queries import get_header_nav
from app.services.media._serializers import row_to_media_public_read
from app.services.redirects.commands import list_redirects
from app.services.site_config.queries import get_site_config
from app.services.site_profile.queries import get_site_profile
from app.services.sites.context import active_site_id


def _model_to_dict(value: Any) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if hasattr(value, "dict"):
        return value.dict()
    if isinstance(value, dict):
        return value
    return dict(value)


def list_export_pages_db(db: Session) -> list[dict[str, Any]]:
    rows = list(
        db.execute(
            select(CmsPage)
            .where(CmsPage.site_id == active_site_id(db), CmsPage.published.is_(True))
            .order_by(CmsPage.nav_order.asc().nulls_first(), CmsPage.path.asc())
        )
        .scalars()
        .all()
    )
    return [serialize_page_row(row) for row in rows]


def list_export_media_db(db: Session) -> list[dict[str, Any]]:
    rows = list(
        db.execute(
            select(Media)
            .where(Media.site_id == active_site_id(db), Media.is_deleted.is_(False), Media.status == "published")
            .order_by(Media.sort_order.asc(), Media.id.desc())
        )
        .scalars()
        .all()
    )
    # The public site reads this file: the public shape, encoded like the API.
    return [to_jsonable_python(row_to_media_public_read(row)) for row in rows]


def build_export_snapshot_db(db: Session) -> dict[str, Any]:
    return {
        "site_profile": _model_to_dict(get_site_profile(db)),
        "site_config": _model_to_dict(get_site_config(db)),
        "header_nav": _model_to_dict(get_header_nav(db)),
        "footer": _model_to_dict(get_footer(db)),
        "pages": list_export_pages_db(db),
        "media": list_export_media_db(db),
        "redirects": list_redirects(db),
    }


def write_export_snapshot_files(
    *,
    snapshot: dict[str, Any],
    snapshot_dir: Path,
    run_id: str,
    settings: ExportSettings,
    preflight: ExportPreflightResult,
) -> dict[str, Any]:
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    site = {
        "site_profile": snapshot.get("site_profile") or {},
        "site_config": snapshot.get("site_config") or {},
        "header_nav": snapshot.get("header_nav") or {},
        "footer": snapshot.get("footer") or {},
        # Old addresses of the site's previous website and their pages now (export/redirects.py).
        "redirects": snapshot.get("redirects") or [],
    }
    pages = list(snapshot.get("pages") or [])
    media = list(snapshot.get("media") or [])
    manifest = {
        "run_id": run_id,
        "created_at": datetime.now(UTC).isoformat(),
        "phase": "snapshot_and_media_copy",
        "settings": _model_to_json(settings),
        "counts": {
            "published_pages": len(pages),
            "published_media": len(media),
            "warnings": len(preflight.warnings),
            "errors": len(preflight.errors),
        },
        "preflight": _model_to_json(preflight),
        "files": {
            "site": "site.json",
            "pages": "pages.json",
            "media": "media.json",
            "manifest": "manifest.json",
        },
    }

    _write_json(snapshot_dir / "site.json", site)
    _write_json(snapshot_dir / "pages.json", {"items": pages})
    _write_json(snapshot_dir / "media.json", {"items": media})
    _write_json(snapshot_dir / "manifest.json", manifest)
    return manifest


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _model_to_json(model: Any) -> Any:
    if hasattr(model, "model_dump"):
        return model.model_dump(mode="json")
    if hasattr(model, "dict"):
        return model.dict()
    return model
