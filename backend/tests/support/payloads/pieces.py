"""A published gallery piece for media and import tests."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Media
from app.services.sites.context import active_site_id

PIECE_PATH = "/media/images/necklaces/blue-tagua.webp"


def seed_piece(db: Session, *, key: str = "blue-tagua", collection: str = "necklaces", category: str = "dyed") -> Media:
    media = Media(
        site_id=active_site_id(db),
        file_key=key,
        slug=key,
        media_role="gallery_item",
        status="published",
        file_path=PIECE_PATH if key == "blue-tagua" else f"/media/images/{collection}/{key}.webp",
        thumb_path="",
        title="Blue tagua necklace",
        alt_text="A necklace of blue tagua nut slices",
        collection=collection,
        category=category,
    )
    db.add(media)
    db.commit()
    return media
