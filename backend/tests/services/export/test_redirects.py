from __future__ import annotations

from pathlib import Path

from app.services.export.redirects import write_home_fallback, write_redirect_pages


def test_an_old_address_gets_a_page_that_moves_to_the_new_one(tmp_path: Path) -> None:
    written = write_redirect_pages(tmp_path, [{"from_path": "/earrings/old-3-inches", "to_path": "/jewelry/earrings/old"}])

    page = (tmp_path / "earrings" / "old-3-inches" / "index.html").read_text()
    assert written == 1
    assert 'content="0; url=/jewelry/earrings/old"' in page
    assert 'location.replace("/jewelry/earrings/old"' in page


def test_the_new_address_carries_the_base_path(tmp_path: Path) -> None:
    write_redirect_pages(tmp_path, [{"from_path": "/about-me", "to_path": "/about"}], base_path="/joyce/")

    assert "url=/joyce/about" in (tmp_path / "about-me" / "index.html").read_text()


def test_a_real_page_at_the_old_address_wins(tmp_path: Path) -> None:
    (tmp_path / "about").mkdir()
    (tmp_path / "about" / "index.html").write_text("real")

    assert write_redirect_pages(tmp_path, [{"from_path": "/about", "to_path": "/elsewhere"}]) == 0
    assert (tmp_path / "about" / "index.html").read_text() == "real"


def test_an_old_address_cannot_reach_outside_the_site(tmp_path: Path) -> None:
    site = tmp_path / "repo"
    site.mkdir()

    assert write_redirect_pages(site, [{"from_path": "/../outside", "to_path": "/"}]) == 0
    assert not (tmp_path / "outside").exists()


def test_an_unknown_address_goes_home(tmp_path: Path) -> None:
    write_home_fallback(tmp_path, base_path="/")

    assert 'content="0; url=/"' in (tmp_path / "404.html").read_text()
