from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models import StoryPage


def default_story_item() -> dict:
    return {
        "id": "story-1",
        "title": "",
        "body": "",
        "materialNote": "",
        "imageFile": "",
    }


def clean_story_item(data: dict) -> dict:
    story_id = data.get("id") or ""
    story_id = str(story_id).strip()
    if not story_id:
        story_id = "story-1"

    return {
        "id": story_id,
        "title": data.get("title") or "",
        "body": data.get("body") or "",
        "materialNote": data.get("materialNote") or "",
        "imageFile": data.get("imageFile") or "",
    }


def load_story_items_db(db: Session) -> list[dict]:
    rows = db.execute(select(StoryPage).order_by(StoryPage.sort_order.asc(), StoryPage.id.asc())).scalars().all()
    items: list[dict] = []
    for row in rows:
        items.append(
            clean_story_item(
                {
                    "id": row.legacy_key or f"story-{row.id}",
                    "title": row.title or "",
                    "body": row.body or "",
                    "materialNote": row.material_note or "",
                    "imageFile": row.image_file_key or "",
                }
            )
        )
    return items


def save_story_items_db(db: Session, data: object) -> None:
    if not isinstance(data, list):
        raise HTTPException(400, "Invalid story")

    cleaned: list[dict] = []
    seen_ids: set[str] = set()

    for item in data:
        if not isinstance(item, dict):
            continue
        cleaned_item = clean_story_item(item)
        story_id = cleaned_item.get("id") or ""
        if story_id in seen_ids:
            continue
        seen_ids.add(story_id)
        cleaned.append(cleaned_item)

    db.query(StoryPage).delete()
    db.flush()

    for idx, item in enumerate(cleaned):
        row = StoryPage(
            legacy_key=str(item.get("id") or "") or None,
            title=str(item.get("title") or ""),
            body=str(item.get("body") or ""),
            material_note=str(item.get("materialNote") or ""),
            image_file_key=str(item.get("imageFile") or "") or None,
            sort_order=idx,
            is_published=True,
        )
        db.add(row)

    db.commit()
