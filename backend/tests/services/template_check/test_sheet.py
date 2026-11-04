from __future__ import annotations

from pathlib import Path

from app.services.template_check.scenes import SceneShot
from app.services.template_check.sheet import sheet_html


def test_the_sheet_holds_each_scene_on_each_screen(tmp_path: Path) -> None:
    picture = tmp_path / "1.jpg"
    picture.write_bytes(b"jpeg")
    shot = SceneShot("/", "Banner of pieces", {"phone": picture, "tablet": picture, "laptop": picture})

    page = sheet_html("Mary Silverwood", "2026-11-04 05:11", [shot], {"/": "Home"})

    assert "<title>Mary Silverwood Scene Sheet</title>" in page
    assert page.count("data:image/jpeg;base64,anBlZw==") == 3
    assert "<h3>Banner of pieces</h3>" in page


def test_a_scene_missing_on_a_screen_says_so(tmp_path: Path) -> None:
    shot = SceneShot("/", "Footer", {})

    assert sheet_html("Mary", "now", [shot], {}).count("Not on this screen") == 3


def test_the_sheet_escapes_words_from_the_site() -> None:
    page = sheet_html("<Mary>", "now", [SceneShot("/", "<b>x</b>", {})], {})

    assert "<Mary>" not in page and "&lt;Mary&gt;" in page
