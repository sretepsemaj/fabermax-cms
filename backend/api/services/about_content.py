from __future__ import annotations

from pathlib import Path
import os
import json

from fastapi import HTTPException

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
CONTENT_DIR = DATA_DIR / "content"
ABOUT_PATH = CONTENT_DIR / "about.json"


def default_person() -> dict:
    return {
        "id": "person-1",
        "enabled": True,
        "name": "",
        "role": "",
        "portraitImageFile": "",
        "bio": "",
        "sections": [{"enabled": False, "title": "My Process", "body": ""}],
        "links": [{"enabled": False, "label": "Press Kit", "url": ""}],
    }


def default_about() -> dict:
    return {
        "hero": {"enabled": True, "title": "About", "subtitle": ""},
        "people": [default_person()],
    }


def _as_bool(value: object, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    return default


def _as_str(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def _clean_section(item: object) -> dict | None:
    if not isinstance(item, dict):
        return None
    return {
        "enabled": _as_bool(item.get("enabled"), False),
        "title": _as_str(item.get("title")),
        "body": _as_str(item.get("body")),
    }


def _clean_link(item: object) -> dict | None:
    if not isinstance(item, dict):
        return None
    return {
        "enabled": _as_bool(item.get("enabled"), False),
        "label": _as_str(item.get("label")),
        "url": _as_str(item.get("url")),
    }


def _clean_person(item: object, *, fallback_id: str) -> dict | None:
    if not isinstance(item, dict):
        return None

    person_id = _as_str(item.get("id")).strip() or fallback_id
    out = {
        "id": person_id,
        "enabled": _as_bool(item.get("enabled"), True),
        "name": _as_str(item.get("name")),
        "role": _as_str(item.get("role")),
        "portraitImageFile": _as_str(item.get("portraitImageFile")),
        "bio": _as_str(item.get("bio")),
        "sections": [],
        "links": [],
    }

    sections = item.get("sections")
    if isinstance(sections, list):
        for s in sections:
            cleaned = _clean_section(s)
            if cleaned is not None:
                out["sections"].append(cleaned)

    links = item.get("links")
    if isinstance(links, list):
        for l in links:
            cleaned = _clean_link(l)
            if cleaned is not None:
                out["links"].append(cleaned)

    if not out["sections"]:
        out["sections"] = [{"enabled": False, "title": "My Process", "body": ""}]
    if not out["links"]:
        out["links"] = [{"enabled": False, "label": "Press Kit", "url": ""}]

    return out


def clean_about(data: object) -> dict:
    base = default_about()
    if not isinstance(data, dict):
        return base

    hero = data.get("hero")
    if isinstance(hero, dict):
        base["hero"]["enabled"] = _as_bool(hero.get("enabled"), base["hero"]["enabled"])
        base["hero"]["title"] = _as_str(hero.get("title") or base["hero"]["title"])
        base["hero"]["subtitle"] = _as_str(hero.get("subtitle"))

    people_in = data.get("people")
    people_out: list[dict] = []
    if isinstance(people_in, list):
        for idx, p in enumerate(people_in):
            cleaned = _clean_person(p, fallback_id=f"person-{idx+1}")
            if cleaned is not None:
                people_out.append(cleaned)

    if people_out:
        base["people"] = people_out

    return base


def load_about() -> dict:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    if not ABOUT_PATH.exists():
        return default_about()

    try:
        data = json.loads(ABOUT_PATH.read_text(encoding="utf-8"))
    except Exception:
        raise HTTPException(500, "Failed to read about.json")

    return clean_about(data)


def save_about(data: object) -> None:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = clean_about(data)
    ABOUT_PATH.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")
