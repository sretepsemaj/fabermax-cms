"""Smaller copies of a picture, so a phone loads a small file and a laptop a sharp one.

Every picture's main file sits at <folder>/webp/<key>.webp. Its smaller sizes
sit beside it at <folder>/sizes/<key>-<width>.webp, one per SIZE_WIDTHS, never
wider than the main file. The pages list them in the img's srcset and the
browser picks the one that fits the screen.

Sizes are made when a picture is saved. A picture saved before sizes existed
gets them the first time one is asked for (ensure_size), and the export copies
them with the main file.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from PIL import Image

from app.services.media._storage import media_url_to_path
from app.services.media.images._processing import save_webp

SIZE_WIDTHS = (640, 1280)
SIZES_DIR = "sizes"
MAIN_DIR = "webp"

_MAIN_URL = re.compile(r"^(?P<folder>/.+)/" + MAIN_DIR + r"/(?P<key>[^/]+)\.webp$")
_SIZE_NAME = re.compile(r"^(?P<key>.+)-(?P<width>\d+)\.webp$")
_TMP_SUFFIX = ".tmp"


def size_paths(main_path: Path) -> list[Path]:
    """Where the sizes of the main file at main_path go."""
    folder = main_path.parent.parent / SIZES_DIR
    return [folder / f"{main_path.stem}-{width}.webp" for width in SIZE_WIDTHS]


def size_urls(main_url: str) -> list[str]:
    """The addresses of a main file's sizes; empty for anything that is not a main file."""
    match = _MAIN_URL.match(main_url.split("?", 1)[0])
    if not match:
        return []
    return [f"{match['folder']}/{SIZES_DIR}/{match['key']}-{width}.webp" for width in SIZE_WIDTHS]


def write_sizes(img: Image.Image, paths: list[Path], *, suffix: str = "") -> None:
    """Write each size of img; `suffix` lets a caller stage them under a temporary name."""
    paths[0].parent.mkdir(parents=True, exist_ok=True)
    for width, path in zip(SIZE_WIDTHS, paths, strict=True):
        save_webp(img, path.with_name(path.name + suffix), max_w=width)


def _main_for(size_path: Path) -> tuple[Path, int] | None:
    match = _SIZE_NAME.match(size_path.name)
    if size_path.parent.name != SIZES_DIR or not match or int(match["width"]) not in SIZE_WIDTHS:
        return None
    return size_path.parent.parent / MAIN_DIR / f"{match['key']}.webp", int(match["width"])


def ensure_size(size_path: Path) -> bool:
    """Make one size from its main file when it is missing. True when the size is there."""
    if size_path.is_file():
        return True
    found = _main_for(size_path)
    if found is None or not found[0].is_file():
        return False
    main, width = found
    size_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = size_path.with_name(f"{size_path.name}.{os.getpid()}{_TMP_SUFFIX}")
    try:
        with Image.open(main) as img:
            save_webp(img, tmp, max_w=width)
        os.replace(tmp, size_path)
    finally:
        tmp.unlink(missing_ok=True)
    return True


def ensure_sizes(main_path: Path) -> int:
    """Make any missing sizes of one main file. Returns how many were made."""
    made = 0
    for path in size_paths(main_path):
        if not path.is_file() and ensure_size(path):
            made += 1
    return made


def delete_sizes(main_url: str | None) -> None:
    for url in size_urls(main_url or ""):
        path = media_url_to_path(url)
        if path is not None and path.is_file():
            path.unlink()


def main_files(folder: Path) -> list[Path]:
    """Every picture's main file under a folder (a site's media folder, or all of them)."""
    return sorted(path for path in folder.rglob(f"{MAIN_DIR}/*.webp") if path.is_file())


def missing_sizes(main_path: Path) -> list[Path]:
    return [path for path in size_paths(main_path) if not path.is_file()]
