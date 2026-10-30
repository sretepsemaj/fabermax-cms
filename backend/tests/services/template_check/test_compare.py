from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from app.services.template_check.compare import compare


def _picture(folder: Path, name: str, *, mark: tuple[int, int, int, int] | None = None, size: tuple[int, int] = (200, 100)) -> None:
    image = Image.new("RGB", size, "white")
    if mark:
        ImageDraw.Draw(image).rectangle(mark, fill="black")
    target = folder / name
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)


def test_the_same_pictures_are_unchanged(tmp_path: Path) -> None:
    for folder in ("approved", "run"):
        _picture(tmp_path / folder, "390/calm/short/quote_centered.png")
    report = compare(tmp_path / "run", tmp_path / "approved")
    assert (report.changed, report.unchanged) == ([], 1)
    assert report.summary() == "Screenshot check: 0 changed, 1 unchanged"


def test_a_moved_part_is_changed_and_drawn_before_and_after(tmp_path: Path) -> None:
    _picture(tmp_path / "approved", "390/calm/short/quote_centered.png", mark=(10, 10, 40, 40))
    _picture(tmp_path / "run", "390/calm/short/quote_centered.png", mark=(60, 10, 90, 40))
    report = compare(tmp_path / "run", tmp_path / "approved")
    assert report.changed == ["390/calm/short/quote_centered.png"]
    with Image.open(tmp_path / "run" / "diff" / "390/calm/short/quote_centered.png") as sheet:
        assert sheet.width == 200 * 3 + 16 * 2
    assert "quote_centered.png" in (tmp_path / "run" / "report.html").read_text()


def test_a_sliver_of_shimmer_is_not_a_change(tmp_path: Path) -> None:
    _picture(tmp_path / "approved", "a.png", size=(1000, 1000))
    _picture(tmp_path / "run", "a.png", size=(1000, 1000), mark=(0, 0, 3, 3))
    assert compare(tmp_path / "run", tmp_path / "approved").changed == []


def test_a_different_size_is_a_change(tmp_path: Path) -> None:
    _picture(tmp_path / "approved", "a.png", size=(200, 100))
    _picture(tmp_path / "run", "a.png", size=(200, 140))
    assert compare(tmp_path / "run", tmp_path / "approved").changed == ["a.png"]


def test_new_and_missing_pictures_are_listed(tmp_path: Path) -> None:
    _picture(tmp_path / "approved", "old.png")
    _picture(tmp_path / "run", "new.png")
    report = compare(tmp_path / "run", tmp_path / "approved")
    assert (report.new, report.missing) == (["new.png"], ["old.png"])
