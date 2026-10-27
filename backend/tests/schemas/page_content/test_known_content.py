"""Content that already exists must pass the strict content models.

The fixtures are the approved content proposals, the shapes of the stored
production pages (with synthetic text), and the frontend's default sections.
Each must validate and round-trip unchanged, apart from the media links that
move from the old {label, url} shape to the section action shape.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from app.cms.templates import _registry as template_registry

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "page_content"
FIXTURE_FILES = sorted(FIXTURES.glob("*.json"))


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _template(value: str):
    definition = template_registry.get_template(value)
    assert definition is not None, value
    return definition


def _legacy_links_as_actions(content: dict[str, Any]) -> dict[str, Any]:
    links = [
        {"label": link["label"], "target_type": "external_url", "page_id": None, "href": link["url"]}
        for link in content["links"]
    ]
    return {**content, "links": links}


def test_page_content_fixtures_exist() -> None:
    assert len(FIXTURE_FILES) >= 10


@pytest.mark.parametrize("path", FIXTURE_FILES, ids=[p.stem for p in FIXTURE_FILES])
def test_known_content_validates_unchanged(path: Path) -> None:
    fixture = _load(path)
    content = fixture["content"]

    stored = _template(fixture["template"]).validate_content(content)

    expected = _legacy_links_as_actions(content) if path.stem == "stored_media_legacy_links" else content
    assert stored == expected


@pytest.mark.parametrize("value", ["home", "contact", "content", "media", "custom"])
def test_template_default_content_validates_unchanged(value: str) -> None:
    definition = _template(value)
    default = definition.get_default_content()

    assert definition.validate_content(default) == default
