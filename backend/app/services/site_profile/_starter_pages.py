from __future__ import annotations

import logging
from contextlib import nullcontext

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.cms_pages.rules import (
    content_fits_template,
    is_untouched_content,
    template_change_needs_new_content,
)
from app.services.site_config.commands import ensure_site_config_row
from app.services.site_profile._site_profile_types import site_profile_type_pages
from app.services.site_starters.cover import starter_cover
from app.services.site_starters.picture_first import home_content
from app.services.sites.context import active_site_id

logger = logging.getLogger(__name__)


def sync_starter_pages_for_site_profile_type(
    db: Session,
    *,
    site_profile_type_key: str | None,
    managed_paths: list[str] | None = None,
    i18n_messages: dict[str, str] | None = None,
) -> dict[str, object]:
    target_pages = site_profile_type_pages(site_profile_type_key, i18n_messages=i18n_messages)
    target_paths = [page.path for page in target_pages]
    if target_pages:
        config = ensure_site_config_row(db, commit=False)
        config.identity_json = {**config.identity_json, 'page_design': 'picture_first'}
    previous_paths = [path for path in (managed_paths or []) if isinstance(path, str) and path.strip()]
    lookup_paths = sorted({*target_paths, *previous_paths})

    existing_by_path: dict[str, CmsPage] = {}
    if lookup_paths:
        rows = db.execute(
            select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.path.in_(lookup_paths))
        ).scalars().all()
        existing_by_path = {row.path: row for row in rows if isinstance(row.path, str)}

    created: list[dict[str, object]] = []
    updated: list[dict[str, object]] = []
    hidden: list[dict[str, object]] = []

    for index, page in enumerate(target_pages):
        existing = existing_by_path.get(page.path)
        if existing is None:
            with starter_cover(db) if page.template == 'home' else nullcontext() as cover:
                destination = next(((p.title, p.path) for p in target_pages if p.path != '/'), (page.title, page.path))
                content = home_content([cover], destination) if cover else {}
                created.append(create_admin_page_db(db, CmsPageCreate(
                    title=page.title, path=page.path,
                    template='content' if page.template == 'media' else page.template,
                    published=True, show_in_nav=True, nav_label=page.title, nav_order=index,
                    seo_title=page.title, seo_description=None, content=content,
                )))
            continue

        update = CmsPageUpdate(
            title=page.title,
            published=True,
            show_in_nav=True,
            nav_label=page.title,
            nav_order=index,
        )
        target_template = page.template
        if target_template == 'media' and existing.template != 'media':
            has_categories = db.scalar(select(CmsPage.id).where(
                CmsPage.site_id == existing.site_id, CmsPage.nav_parent_id == existing.id,
                CmsPage.published.is_(True), CmsPage.template == 'media',
            ).limit(1)) is not None
            if not has_categories:
                target_template = 'content'
        _apply_starter_template(update, existing, target_template)
        updated.append(update_admin_page_db(db, existing, update))

    stale_paths = [path for path in previous_paths if path not in target_paths]
    for path in stale_paths:
        existing = existing_by_path.get(path)
        if existing is None:
            continue
        hidden.append(
            update_admin_page_db(
                db,
                existing,
                CmsPageUpdate(
                    show_in_nav=False,
                    nav_order=None,
                ),
            )
        )

    return {
        "managed_paths": target_paths,
        "created": created,
        "updated": updated,
        "hidden": hidden,
    }


def _apply_starter_template(update: CmsPageUpdate, existing: CmsPage, template: str) -> None:
    """Move an existing page to the starter template without discarding the owner's content.

    An untouched page switches and gets the new template's default. Edited
    content is carried over only when it fits the new template as it is;
    otherwise the page keeps its template and content.
    """
    if existing.template == template:
        return
    if is_untouched_content(existing.template, existing.content_json):
        update.template = template
        update.content = {}
        return
    if not template_change_needs_new_content(existing.template, template) and content_fits_template(
        template, existing.content_json
    ):
        update.template = template
        return
    logger.warning(
        "Starter page %s keeps template %r: its edited content does not fit %r",
        existing.path,
        existing.template,
        template,
    )
