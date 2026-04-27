from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageRead, CmsPageUpdate
from app.utils.paths import normalize_page_path


RESERVED_PATHS = {
    "/",
    "/photos",
}
RESERVED_PATH_PREFIXES = {
    "/admin",
    "/api",
}


def _payload_to_update_dict(payload: CmsPageUpdate) -> dict:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)
    return payload.dict(exclude_unset=True)


def _serialize_page(page: CmsPage) -> CmsPageRead:
    return CmsPageRead(
        id=page.id,
        title=page.title,
        path=page.path,
        template=page.template,
        published=page.published,
        show_in_nav=page.show_in_nav,
        nav_label=page.nav_label,
        nav_order=page.nav_order,
        seo_title=page.seo_title,
        seo_description=page.seo_description,
        content=page.content_json,
        created_at=page.created_at,
        updated_at=page.updated_at,
    )


def _validate_page_path(
    db: Session, path: str, *, exclude_page_id: int | None = None
) -> str:
    normalized_path = normalize_page_path(path)
    if normalized_path in RESERVED_PATHS:
        if normalized_path == "/":
            raise HTTPException(
                status_code=400,
                detail="The root path / is reserved for the home page route",
            )
        if normalized_path == "/photos":
            raise HTTPException(
                status_code=400,
                detail="The /photos route is reserved for the photos landing page",
            )
        raise HTTPException(status_code=400, detail="Reserved path")
    if any(
        normalized_path == prefix or normalized_path.startswith(f"{prefix}/")
        for prefix in RESERVED_PATH_PREFIXES
    ):
        raise HTTPException(
            status_code=400, detail="The admin and API namespaces are reserved"
        )

    existing_page = db.execute(
        select(CmsPage).where(CmsPage.path == normalized_path)
    ).scalar_one_or_none()
    if existing_page is not None and existing_page.id != exclude_page_id:
        raise HTTPException(status_code=400, detail="Path already exists")

    return normalized_path


def list_published_pages(db: Session) -> list[CmsPageRead]:
    pages = (
        db.execute(
            select(CmsPage)
            .where(CmsPage.published.is_(True))
            .order_by(CmsPage.nav_order.asc(), CmsPage.path.asc())
        )
        .scalars()
        .all()
    )
    return [_serialize_page(page) for page in pages]


def list_admin_pages(db: Session) -> list[CmsPageRead]:
    pages = (
        db.execute(
            select(CmsPage).order_by(CmsPage.nav_order.asc(), CmsPage.path.asc())
        )
        .scalars()
        .all()
    )
    return [_serialize_page(page) for page in pages]


def get_published_page_by_path(db: Session, path: str) -> CmsPageRead:
    normalized_path = normalize_page_path(path)
    page = db.execute(
        select(CmsPage).where(
            CmsPage.path == normalized_path, CmsPage.published.is_(True)
        )
    ).scalar_one_or_none()
    if page is None:
        raise HTTPException(status_code=404, detail="Page not found or not published")
    return _serialize_page(page)


def get_page_by_id(db: Session, page_id: int) -> CmsPage:
    page = db.get(CmsPage, page_id)
    if page is None:
        raise HTTPException(status_code=404, detail="Page not found")
    return page


def create_page(db: Session, payload: CmsPageCreate) -> CmsPageRead:
    normalized_path = _validate_page_path(db, payload.path)
    page = CmsPage(
        title=payload.title,
        path=normalized_path,
        template=payload.template,
        published=payload.published,
        show_in_nav=payload.show_in_nav,
        nav_label=payload.nav_label,
        nav_order=payload.nav_order,
        seo_title=payload.seo_title,
        seo_description=payload.seo_description,
        content_json=payload.content,
    )
    db.add(page)
    db.commit()
    db.refresh(page)
    return _serialize_page(page)


def update_page(db: Session, page: CmsPage, payload: CmsPageUpdate) -> CmsPageRead:
    data = _payload_to_update_dict(payload)
    if "path" in data:
        page.path = _validate_page_path(db, data["path"], exclude_page_id=page.id)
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
    return _serialize_page(page)


def delete_page(db: Session, page: CmsPage) -> None:
    db.delete(page)
    db.commit()
