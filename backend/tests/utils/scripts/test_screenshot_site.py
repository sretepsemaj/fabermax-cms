from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from app.core.config import DATA_DIR
from app.utils.scripts.screenshot_site import page_paths, screenshot_dir, shot_name


@pytest.fixture
def export_repo(tmp_path: Path) -> Path:
    """A static export: home, two pages, a category page, item pages, and build files."""
    for page in ["", "about", "earrings", "earrings/pieces", "earrings/pieces/ruby", "earrings/pieces/onyx",
                 "earrings/pieces/jade", "_astro/chunk", "media/sites/x"]:
        folder = tmp_path / page
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text("<html></html>")
    return tmp_path


def test_every_page_one_level_deep_is_taken(export_repo: Path) -> None:
    assert page_paths(export_repo, pieces=0) == ["/", "/about/", "/earrings/"]


def test_only_the_first_item_pages_are_taken(export_repo: Path) -> None:
    assert page_paths(export_repo, pieces=2)[3:] == ["/earrings/pieces/jade/", "/earrings/pieces/onyx/"]


@pytest.mark.parametrize(
    ("path", "width", "name"),
    [("/", 390, "home-390.png"), ("/earrings/", 1280, "earrings-1280.png"),
     ("/earrings/pieces/onyx/", 390, "earrings--pieces--onyx-390.png")],
)
def test_shot_names_say_the_page_and_width(path: str, width: int, name: str) -> None:
    assert shot_name(path, width) == name


def test_screenshots_go_to_the_data_folder_by_site_and_time() -> None:
    folder = screenshot_dir("joyce-check", "before", now=datetime(2026, 10, 28, 17, 30, 5))

    assert folder == DATA_DIR / "screenshots" / "joyce-check" / "20261028-173005-before"
