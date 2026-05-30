from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate
from app.schemas.orion import OrionSiteProfileProposal
from app.services.cms_pages.commands import create_admin_page_db
from app.utils.paths import normalize_page_path


def _starter_page_metadata(page: dict[str, object]) -> dict[str, object]:
    return {
        "id": page.get("id"),
        "title": page.get("title"),
        "path": page.get("path"),
        "template": page.get("template"),
        "published": page.get("published"),
        "show_in_nav": page.get("show_in_nav"),
        "nav_label": page.get("nav_label"),
        "nav_order": page.get("nav_order"),
    }


def ensure_site_profile_default_pages(
    db: Session,
    proposal: OrionSiteProfileProposal,
) -> dict[str, list[dict[str, object]]]:
    created_pages: list[dict[str, object]] = []
    warnings: list[dict[str, object]] = []
    existing_paths = {
        path
        for path in db.execute(select(CmsPage.path)).scalars().all()
        if isinstance(path, str)
    }

    for index, page in enumerate(proposal.default_pages):
        path = normalize_page_path(page.path)
        if path in existing_paths:
            warnings.append(
                {
                    "title": page.title,
                    "path": path,
                    "template": page.template,
                    "reason": "path_already_exists",
                }
            )
            continue

        try:
            page_payload = {
                "title": page.title,
                "path": path,
                "template": page.template,
                "published": False,
                "show_in_nav": True,
                "nav_label": page.title,
                "nav_order": index,
                "seo_title": page.title,
                "seo_description": None,
                "content": {},
            }
            created = create_admin_page_db(
                db,
                CmsPageCreate(**page_payload),
            )
            created_pages.append(_starter_page_metadata(created))
            existing_paths.add(path)
        except HTTPException as error:
            db.rollback()
            warnings.append(
                {
                    "title": page.title,
                    "path": path,
                    "template": page.template,
                    "reason": str(error.detail or "page_create_failed"),
                }
            )
        except Exception as error:
            db.rollback()
            warnings.append(
                {
                    "title": page.title,
                    "path": path,
                    "template": page.template,
                    "reason": str(error) or "page_create_failed",
                }
            )

    return {
        "created": created_pages,
        "warnings": warnings,
    }
