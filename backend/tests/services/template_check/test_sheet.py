from __future__ import annotations

from pathlib import Path

from app.services.template_check.scenes import SCREENS, SceneShot
from app.services.template_check.sheet import sheet_html
from app.services.template_check.signoff import SignOff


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

    assert sheet_html("Mary", "now", [shot], {}).count("Not on this screen") == len(SCREENS)


def test_the_sheet_escapes_words_from_the_site() -> None:
    page = sheet_html("<Mary>", "now", [SceneShot("/", "<b>x</b>", {})], {})

    assert "<Mary>" not in page and "&lt;Mary&gt;" in page


def test_the_catalog_gives_each_scene_a_box_named_for_its_template() -> None:
    page = sheet_html("Mary", "now", [SceneShot("/scene-catalog", "Quote · Centered", {})], {}, picks=True)

    assert 'data-pick="Quote"' in page
    assert 'id="pick-copy"' in page


def test_a_plain_sheet_has_no_boxes() -> None:
    assert "data-pick" not in sheet_html("Mary", "now", [SceneShot("/", "Quote · Centered", {})], {})


def test_a_scene_note_shows_under_its_name() -> None:
    page = sheet_html("Mary", "now", [SceneShot("/", "Quote", {})], {}, notes={"Quote": "Words people said."})

    assert "<p>Words people said.</p>" in page


def test_the_sheet_puts_the_signoff_checklist_first() -> None:
    signoff = SignOff()
    signoff.add("home", "phone")
    signoff.add("home", "laptop", "Home: 950 px tall on a 900 px screen")
    page = sheet_html("Mary", "now", [SceneShot("/", "Footer", {})], {}, signoff=signoff)

    assert page.index("Sign-off checklist") < page.index("<h3>Footer</h3>")
    assert "✗ fix" in page and "Home: 950 px tall on a 900 px screen" in page
