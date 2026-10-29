"""Seeds and model answers shared by the section builder tests."""
from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.models import Media
from app.services.orion.model import OrionModelResult
from app.services.sites.context import active_site_id

PIECE_PATH = "/media/images/necklaces/blue-tagua.webp"

LAYOUT = """<section class="story">
  <img class="story-photo" data-slot="photo" data-kind="image">
  <div class="story-copy">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <div class="fm-prose" data-slot="story" data-kind="rich_text"></div>
  </div>
</section>"""
CSS = ".story { display: grid; gap: var(--site-space-5); }"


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


def answer(**changes: Any) -> dict[str, Any]:
    """A good answer from the model; pass a field to change it."""
    values = {
        "photo": {"path": PIECE_PATH, "alt": "A necklace of blue tagua nut slices"},
        "title": "Blue tagua",
        "story": "Slices of tagua nut, dyed by hand.",
    }
    return {
        "description": "A necklace beside its story.",
        "tags": ["product feature"],
        "source": LAYOUT,
        "css": CSS,
        "values_json": json.dumps(values),
        "notes": "",
    } | changes


def model_result(output: dict[str, Any] | None, *, status: str = "completed", tokens: int = 100) -> OrionModelResult:
    return OrionModelResult(
        provider="openai",
        model="gpt-test",
        status=status,
        output=output,
        usage={"input_tokens": tokens, "output_tokens": tokens // 2, "input_tokens_details": {"cached_tokens": 10}},
    )
