from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages._draw_policy import (
    check_draw_policy_db,
    default_draw_content_db,
)
from app.services.cms_pages._layouts import check_layout_changes
from app.services.cms_pages._nav import release_nav_children_db, validate_nav_parent_db
from app.services.cms_pages._paths import validate_page_path_db
from app.services.cms_pages._picture_limit import check_picture_limit_db
from app.services.cms_pages._serializers import serialize_page_row
from app.services.cms_pages._templates import (
    content_for_home,
    prepare_create_fields,
    prepare_update_fields,
)
from app.services.cms_pages.errors import CmsPageError
from app.services.sites.context import active_site_id


def create_admin_page_db(
    db: Session, payload: CmsPageCreate, *, may_edit_layouts: bool = True, commit: bool = True,
) -> dict[str, Any]:
    """`may_edit_layouts` is False for site owners and editors: see _layouts."""
    page = build_page_row_db(db, payload, may_edit_layouts=may_edit_layouts)
    db.add(page)
    db.commit() if commit else db.flush()
    db.refresh(page)

    return serialize_page_row(page)


def build_page_row_db(db: Session, payload: CmsPageCreate, *, may_edit_layouts: bool = True) -> CmsPage:
    """A new page checked like any create, not yet added or committed, so a
    larger change (such as grouping pages in the menu) can include it."""
    payload = payload.model_copy(update={"content": default_draw_content_db(db, payload.template, payload.content)})
    data = prepare_create_fields(payload)
    check_layout_changes(None, data['content'], may_edit_layouts=may_edit_layouts)
    # Check the original too: compilation can discard undrawn values.
    check_draw_policy_db(db, payload.template, payload.content)
    check_draw_policy_db(db, data["template"], data["content"])
    check_picture_limit_db(db, data["template"], data["content"])
    normalized_path = validate_page_path_db(
        db,
        data["path"],
        template=data["template"],
    )

    if data["template"] == "home" and data["nav_parent_id"] is not None:
        raise CmsPageError(code="ADMIN_MENU_HOME", message="Home must stay at the top level of the menu", status_code=422)
    return CmsPage(
        site_id=active_site_id(db),
        title=data["title"],
        path=normalized_path,
        template=data["template"],
        published=data["published"],
        show_in_nav=data["show_in_nav"],
        show_children_as_dropdown=data["show_children_as_dropdown"],
        nav_label=data["nav_label"],
        nav_order=data["nav_order"],
        nav_parent_id=validate_nav_parent_db(db, data["nav_parent_id"]),
        seo_title=data["seo_title"],
        seo_description=data["seo_description"],
        content_json=data["content"],
    )


def update_admin_page_db(
    db: Session,
    page: CmsPage | dict[str, Any],
    payload: CmsPageUpdate,
    *,
    may_edit_layouts: bool = True,
    commit: bool = True,
) -> dict[str, Any]:
    # A caller may pass the serialized create result. Trust only its identity,
    # resolve it within the active tenant, and validate against the stored row.
    if isinstance(page, dict):
        stored = db.scalar(select(CmsPage).where(CmsPage.id == page.get("id"), CmsPage.site_id == active_site_id(db)))
        if stored is None:
            raise CmsPageError(code="ADMIN_PAGE_NOT_FOUND", message="Page not found", status_code=404)
        page = stored
    elif page.site_id != active_site_id(db):
        raise CmsPageError(code="ADMIN_PAGE_NOT_FOUND", message="Page not found", status_code=404)
    raw = payload.model_dump(exclude_unset=True)
    effective_template = raw.get("template", page.template)
    effective_content = raw.get("content", page.content_json)
    if "content" in raw:
        effective_content = default_draw_content_db(db, effective_template, effective_content)
        payload = payload.model_copy(update={"content": effective_content})
    if "content" not in raw and effective_template == "home" and page.template in {"content", "contact"} and effective_content:
        effective_content = content_for_home(effective_content)
    data = prepare_update_fields(
        payload,
        current_template=page.template,
        current_content=page.content_json,
    )
    if "content" in data:
        check_layout_changes(page.content_json, data["content"], may_edit_layouts=may_edit_layouts)
    check_draw_policy_db(db, effective_template, effective_content, page=page)
    if data.get("template", page.template) == "home" and data.get("nav_parent_id", page.nav_parent_id) is not None:
        raise CmsPageError(code="ADMIN_MENU_HOME", message="Home must stay at the top level of the menu", status_code=422)
    check_picture_limit_db(
        db, data.get("template", page.template), data.get("content", page.content_json), page=page,
    )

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

    if "show_children_as_dropdown" in data:
        page.show_children_as_dropdown = data["show_children_as_dropdown"]

    if "nav_label" in data:
        page.nav_label = data["nav_label"]

    if "nav_order" in data:
        page.nav_order = data["nav_order"]

    if "nav_parent_id" in data:
        page.nav_parent_id = validate_nav_parent_db(db, data["nav_parent_id"], page_id=page.id)

    # Compare before assignment: the editor sends SEO even on content-only saves.
    # Only edge whitespace and empty/None are equivalent; case and inner spaces matter.
    seo_changed = any(
        (data[field] or "").strip() != (getattr(page, field) or "").strip()
        for field in ("seo_title", "seo_description") if field in data
    )

    if "seo_title" in data:
        page.seo_title = data["seo_title"]

    if "seo_description" in data:
        page.seo_description = data["seo_description"]

    if "content" in data:
        page.content_json = data["content"]

    if seo_changed or payload.seo_checked:
        page.seo_unchecked = False

    db.commit() if commit else db.flush()
    db.refresh(page)

    return serialize_page_row(page)


def delete_admin_page_db(db: Session, page: CmsPage) -> None:
    release_nav_children_db(db, page.id)
    db.delete(page)
    db.commit()
