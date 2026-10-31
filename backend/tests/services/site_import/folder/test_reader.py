from __future__ import annotations

from pathlib import Path

import pytest

from app.services.site_import.fetch import ImportFetchError
from app.services.site_import.folder.reader import (
    FolderFetcher,
    folder_title,
    read_folder,
)


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    root = tmp_path / "work"
    for path in [
        "Studio-Logo.jpg", "Wide30x60.jpg", "Unspoken_Series/Fate30x30_1780.jpeg",
        "Unspoken_Series/Ghosts9x42_1060.jpeg", "botanicals/January12x12_390.jpeg", "about/me.jpg", "empty/.DS_Store",
    ]:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(b"photo")
    (root / "about" / "about.txt").write_text("Artist Statement\n\nI make art.\n\nPa55word!", encoding="utf-8")
    (root / "home").mkdir()
    (root / "home" / "home.txt").write_text("Welcome to the studio.", encoding="utf-8")
    (root / "contact").mkdir()
    (root / "contact" / "contact.txt").write_text("me@example.com", encoding="utf-8")
    (root / "order.txt").write_text("Unspoken_Series\nbotanicals\n", encoding="utf-8")
    return root


def test_each_folder_of_photos_is_a_series_in_the_order_given(folder: Path) -> None:
    plan = read_folder(folder)
    assert [(c.path, c.title, len(c.products)) for c in plan.collections] == [
        ("/unspoken", "Unspoken", 2), ("/botanicals", "Botanicals", 1),
    ]


def test_pieces_are_named_from_their_files_with_the_size_and_no_price(folder: Path) -> None:
    piece = read_folder(folder).collections[0].products[0]
    assert (piece.title, piece.description, piece.price) == ("Fate", "Size: 30 × 30 inches", None)
    assert piece.image_urls == ["Unspoken_Series/Fate30x30_1780.jpeg"]


def test_folders_with_text_are_pages_and_home_takes_the_top_photos(folder: Path) -> None:
    pages = {page.path: page for page in read_folder(folder).pages}
    assert [(page.kind, page.title) for page in pages.values()] == [("home", "Home"), ("text", "About"), ("contact", "Contact")]
    assert [block.type for block in pages["/"].blocks] == ["paragraph", "image"]
    assert pages["/contact"].emails == ["me@example.com"]


def test_the_logo_and_password_lines_are_left_out_and_noted(folder: Path) -> None:
    plan = read_folder(folder)
    about = next(page for page in plan.pages if page.path == "/about")
    assert "Pa55word!" not in [block.text for block in about.blocks]
    assert any("Studio-Logo.jpg" in note for note in plan.notes)
    assert any("passwords" in note for note in plan.notes)
    assert any("empty" in note for note in plan.notes)


def test_folder_names_read_as_titles() -> None:
    assert folder_title("king_of_the_road") == "King of the Road"
    assert folder_title("larger_than_life") == "Larger than Life"


def test_the_fetcher_never_reads_outside_the_folder(folder: Path) -> None:
    fetcher = FolderFetcher(folder)
    assert fetcher.get_file("Wide30x60.jpg") == (b"photo", "image/jpeg")
    with pytest.raises(ImportFetchError):
        fetcher.get_file("../outside.txt")
