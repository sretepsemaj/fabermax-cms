from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.utils.paths import normalize_page_path


RESERVED_PATHS = {
    "/",
    "/assets",
}

RESERVED_PATH_PREFIXES = {
    "/admin",
    "/api",
}


def validate_page_path_db(
    db: Session,
    path: str,
    *,
    exclude_page_id: int | None = None,
) -> str:
    normalized_path = normalize_page_path(path)

    if normalized_path in RESERVED_PATHS:
        if normalized_path == "/":
            raise HTTPException(
                status_code=400,
                detail="The root path / is reserved for the home page route",
            )

        raise HTTPException(
            status_code=400,
            detail=f"The {normalized_path} route is reserved",
        )

    if any(
        normalized_path == prefix or normalized_path.startswith(f"{prefix}/")
        for prefix in RESERVED_PATH_PREFIXES
    ):
        raise HTTPException(
            status_code=400,
            detail="The admin and API namespaces are reserved",
        )

    existing_page = db.execute(
        select(CmsPage).where(CmsPage.path == normalized_path)
    ).scalar_one_or_none()

    if existing_page is not None and existing_page.id != exclude_page_id:
        raise HTTPException(status_code=400, detail="Path already exists")

    return normalized_path