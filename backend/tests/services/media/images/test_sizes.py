from __future__ import annotations

from pathlib import Path

from PIL import Image

from app.services.media.images.sizes import ensure_size, size_paths, size_urls

MAIN_URL = "/media/sites/abc/images/library/webp/bowl-1a2b.webp"


def _main_file(folder: Path, width: int, height: int) -> Path:
    path = folder / "images" / "library" / "webp" / "bowl-1a2b.webp"
    path.parent.mkdir(parents=True)
    Image.new("RGB", (width, height), (200, 80, 40)).save(path, format="WEBP")
    return path


def test_size_urls_sit_beside_the_main_file() -> None:
    assert size_urls(MAIN_URL) == [
        "/media/sites/abc/images/library/sizes/bowl-1a2b-640.webp",
        "/media/sites/abc/images/library/sizes/bowl-1a2b-1280.webp",
    ]


def test_a_thumbnail_has_no_sizes() -> None:
    assert size_urls("/media/sites/abc/images/library/thumbs/bowl-1a2b-thumb.webp") == []


def test_ensure_size_makes_a_missing_size_from_its_main_file(tmp_path: Path) -> None:
    small = size_paths(_main_file(tmp_path, 2000, 1000))[0]

    assert ensure_size(small) is True
    with Image.open(small) as img:
        assert img.size == (640, 320)


def test_a_size_is_never_wider_than_its_main_file(tmp_path: Path) -> None:
    small = size_paths(_main_file(tmp_path, 300, 200))[0]

    ensure_size(small)

    with Image.open(small) as img:
        assert img.size == (300, 200)


def test_ensure_size_makes_nothing_for_a_width_not_offered(tmp_path: Path) -> None:
    main = _main_file(tmp_path, 2000, 1000)
    odd = main.parent.parent / "sizes" / "bowl-1a2b-999.webp"

    assert ensure_size(odd) is False
    assert not odd.exists()


def test_ensure_size_makes_nothing_without_a_main_file(tmp_path: Path) -> None:
    missing = tmp_path / "images" / "library" / "sizes" / "gone-640.webp"

    assert ensure_size(missing) is False
