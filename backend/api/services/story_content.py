from __future__ import annotations

from pathlib import Path
import os
import json

from fastapi import HTTPException

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
CONTENT_DIR = DATA_DIR / "content"
STORY_PATH = CONTENT_DIR / "story.json"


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


def load_story_items() -> list[dict]:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    if not STORY_PATH.exists():
        return []

    try:
        data = json.loads(STORY_PATH.read_text(encoding="utf-8"))
    except Exception:
        raise HTTPException(500, "Failed to read story.json")

    if isinstance(data, list):
        items: list[dict] = []
        for item in data:
            if isinstance(item, dict):
                items.append(clean_story_item(item))
        return items

    if isinstance(data, dict):
        if "sections" in data and "body" not in data:
            return [
                clean_story_item(
                    {
                        "id": "story-1",
                        "title": data.get("title") or "",
                        "body": data.get("intro") or "",
                        "materialNote": "",
                        "imageFile": "",
                    }
                )
            ]

        if "title" in data or "body" in data or "imageFile" in data:
            return [clean_story_item({"id": data.get("id") or "story-1", **data})]

    return []


def save_story_items(data: object) -> None:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)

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

    STORY_PATH.write_text(
        json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8"
    )
