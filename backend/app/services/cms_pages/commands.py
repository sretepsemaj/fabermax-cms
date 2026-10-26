from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages._paths import validate_page_path_db
from app.services.cms_pages._payloads import payload_to_update_dict
from app.services.cms_pages._serializers import serialize_page_row
from app.services.cms_pages._templates import (
    normalize_create_page_payload,
    normalize_update_page_payload,
)


def create_admin_page_db(db: Session, payload: CmsPageCreate) -> dict[str, Any]:
    normalized_payload = normalize_create_page_payload(payload)
    normalized_path = validate_page_path_db(
        db,
        normalized_payload.path,
        template=normalized_payload.template,
    )

    page = CmsPage(
        title=normalized_payload.title,
        path=normalized_path,
        template=normalized_payload.template,
        published=normalized_payload.published,
        show_in_nav=normalized_payload.show_in_nav,
        nav_label=normalized_payload.nav_label,
        nav_order=normalized_payload.nav_order,
        seo_title=normalized_payload.seo_title,
        seo_description=normalized_payload.seo_description,
        content_json=normalized_payload.content,
    )

    db.add(page)
    db.commit()
    db.refresh(page)

    return serialize_page_row(page)


def update_admin_page_db(
    db: Session,
    page: CmsPage,
    payload: CmsPageUpdate,
) -> dict[str, Any]:
    normalized_payload = normalize_update_page_payload(
        payload,
        current_template=page.template,
        current_content=page.content_json,
    )
    data = payload_to_update_dict(normalized_payload)

    # The path rules depend on the template (only Home may live at /), so a
    # template change must re-check the current path even when path is not sent.
    if "path" in data or "template" in data:
        page.path = validate_page_path_db(
            db,
            data.get("path", page.path),
            template=data.get("template", page.template),
            exclude_page_id=page.id,
        )

    if "title" in data:
        page.title = data["title"]

    if "template" in data:
        page.template = data["template"]

    if "published" in data:
        page.published = data["published"]

    if "show_in_nav" in data:
        page.show_in_nav = data["show_in_nav"]

    if "nav_label" in data:
        page.nav_label = data["nav_label"]

    if "nav_order" in data:
        page.nav_order = data["nav_order"]

    if "seo_title" in data:
        page.seo_title = data["seo_title"]

    if "seo_description" in data:
        page.seo_description = data["seo_description"]

    if "content" in data:
        page.content_json = data["content"]

    db.commit()
    db.refresh(page)

    return serialize_page_row(page)


def delete_admin_page_db(db: Session, page: CmsPage) -> None:
    db.delete(page)
    db.commit()
