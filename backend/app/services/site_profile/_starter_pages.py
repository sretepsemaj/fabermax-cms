from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.site_profile._starter_categories import starter_category_pages


def sync_starter_pages_for_category(
    db: Session,
    *,
    starter_category_key: str | None,
    managed_paths: list[str] | None = None,
) -> dict[str, object]:
    target_pages = starter_category_pages(starter_category_key)
    target_paths = [page.path for page in target_pages]
    previous_paths = [path for path in (managed_paths or []) if isinstance(path, str) and path.strip()]
    lookup_paths = sorted({*target_paths, *previous_paths})

    existing_by_path: dict[str, CmsPage] = {}
    if lookup_paths:
        rows = db.execute(select(CmsPage).where(CmsPage.path.in_(lookup_paths))).scalars().all()
        existing_by_path = {row.path: row for row in rows if isinstance(row.path, str)}

    created: list[dict[str, object]] = []
    updated: list[dict[str, object]] = []
    hidden: list[dict[str, object]] = []

    for index, page in enumerate(target_pages):
        existing = existing_by_path.get(page.path)
        if existing is None:
            created.append(
                create_admin_page_db(
                    db,
                    CmsPageCreate(
                        title=page.title,
                        path=page.path,
                        template=page.template,
                        published=True,
                        show_in_nav=True,
                        nav_label=page.title,
                        nav_order=index,
                        seo_title=page.title,
                        seo_description=None,
                        content={},
                    ),
                )
            )
            continue

        updated.append(
            update_admin_page_db(
                db,
                existing,
                CmsPageUpdate(
                    title=page.title,
                    path=None,
                    template=page.template,
                    published=True,
                    show_in_nav=True,
                    nav_label=page.title,
                    nav_order=index,
                    seo_title=None,
                    seo_description=None,
                    content=None,
                ),
            )
        )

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
                    title=None,
                    path=None,
                    template=None,
                    published=None,
                    show_in_nav=False,
                    nav_label=None,
                    nav_order=None,
                    seo_title=None,
                    seo_description=None,
                    content=None,
                ),
            )
        )

    return {
        "managed_paths": target_paths,
        "created": created,
        "updated": updated,
        "hidden": hidden,
    }
