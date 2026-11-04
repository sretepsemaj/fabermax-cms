"""Naming what a site's pieces are made of (their medium, "Pastel"), many at once.

For a store whose pieces came without it, such as an import from a site that
never said: every piece of a category, or of the whole site, gets the same
medium. Only pieces with no medium yet are changed, unless asked to overwrite,
so a medium set by hand is kept and the same command can run twice.
"""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media
from app.services.sites.context import active_site_id

PIECE_ROLE = "media_image"


@dataclass(frozen=True)
class MaterialsChange:
    changed: int
    kept: int


def set_piece_materials_db(
    db: Session, materials: list[str], *, category: str | None = None, overwrite: bool = False, apply: bool = False,
) -> MaterialsChange:
    """The active site's pieces (of one category, or all) get `materials`; written only with apply."""
    query = select(Media).where(
        Media.site_id == active_site_id(db), Media.media_role == PIECE_ROLE, Media.is_deleted.is_(False),
    )
    if category is not None:
        query = query.where(Media.category == category)
    changed = kept = 0
    for piece in db.execute(query).scalars().all():
        if piece.materials_json and not overwrite:
            kept += 1
            continue
        changed += 1
        if apply:
            piece.materials_json = list(materials)
    if apply:
        db.commit()
    return MaterialsChange(changed=changed, kept=kept)
