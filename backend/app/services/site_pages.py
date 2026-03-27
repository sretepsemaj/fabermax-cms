from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SitePage


ALLOWED_TEMPLATES: set[str] = {"custom", "photos", "contact", "about", "story"}


def normalize_path(path: str) -> str:
    p = (path or "").strip()
    if not p:
        return "/"
    if not p.startswith("/"):
        p = f"/{p}"
    if p != "/":
        p = p.rstrip("/")
    return p


def clean_page(data: object) -> dict:
    if not isinstance(data, dict):
        raise HTTPException(400, "Invalid page")

    path = normalize_path(str(data.get("path") or ""))
    if path == "/admin" or path.startswith("/admin/"):
        raise HTTPException(400, "Reserved path")
    if path.startswith("/api"):
        raise HTTPException(400, "Reserved path")

    title = str(data.get("title") or "").strip()
    template = str(data.get("template") or "custom").strip().lower() or "custom"
    body = str(data.get("body") or "")
    sort_order = int(data.get("sortOrder") or 0)
    is_published = bool(data.get("isPublished") if "isPublished" in data else True)

    if template not in ALLOWED_TEMPLATES:
        raise HTTPException(400, "Invalid template")

    return {
        "path": path,
        "title": title,
        "template": template,
        "body": body,
        "sortOrder": sort_order,
        "isPublished": is_published,
    }


def page_to_dict(row: SitePage) -> dict:
    return {
        "id": int(row.id),
        "path": str(row.path or "/"),
        "title": str(row.title or ""),
        "template": str(row.template or "custom"),
        "body": str(row.body or ""),
        "sortOrder": int(row.sort_order or 0),
        "isPublished": bool(row.is_published),
    }


def list_pages_admin(db: Session) -> list[dict]:
    rows = db.execute(select(SitePage).order_by(SitePage.sort_order.asc(), SitePage.path.asc())).scalars().all()
    return [page_to_dict(r) for r in rows]


def get_page_by_path(db: Session, path: str) -> SitePage | None:
    p = normalize_path(path)
    return db.execute(select(SitePage).where(SitePage.path == p)).scalars().first()


def load_page_public(db: Session, path: str) -> dict:
    row = get_page_by_path(db, path)
    if row is None or not bool(row.is_published):
        raise HTTPException(404, "Not found")
    return page_to_dict(row)


def upsert_page_admin(db: Session, data: object) -> dict:
    cleaned = clean_page(data)

    row = get_page_by_path(db, cleaned["path"])
    if row is None:
        row = SitePage(path=cleaned["path"])
        db.add(row)

    row.title = str(cleaned["title"])
    row.template = str(cleaned["template"])
    row.body = str(cleaned["body"])
    row.sort_order = int(cleaned["sortOrder"])
    row.is_published = bool(cleaned["isPublished"])

    db.commit()
    db.refresh(row)
    return page_to_dict(row)


def delete_page_admin(db: Session, path: str) -> dict:
    row = get_page_by_path(db, path)
    if row is None:
        raise HTTPException(404, "Not found")

    db.delete(row)
    db.commit()
    return {"ok": True}
