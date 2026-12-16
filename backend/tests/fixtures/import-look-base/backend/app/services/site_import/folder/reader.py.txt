"""Reading a folder of an artist's work into an ImportPlan, the same shape a website import gives.

For a site that starts from the customer's own files rather than an old
website (Wendy's "Larger than Life" folder):

- Each subfolder of photos is a series: a collection of products, one per
  photo, named from the file name (names.py), with no price.
- A subfolder with a .txt file is a page: "home", "contact" or a text page
  named after the folder ("about" is About). Its photos go with its words.
- Photos at the top are the home page's; a file named like a logo is left
  out, since the logo is set under Site settings.
- order.txt at the top, one folder name per line, puts series and pages in
  that order; the rest follow alphabetically. Photos in a series follow
  their file names.

The photos' addresses in the plan are their paths inside the folder;
FolderFetcher hands their bytes to the apply step, which stores them as an
upload would.
"""
from __future__ import annotations

import mimetypes
from pathlib import Path

from app.schemas.site_import import (
    ImportBlock,
    ImportCollection,
    ImportPage,
    ImportPageKind,
    ImportPlan,
    ImportProduct,
)
from app.services.site_import.apply.titles import with_size
from app.services.site_import.fetch import ImportFetchError
from app.services.site_import.folder.names import piece_name
from app.services.site_import.folder.text import page_words
from app.utils.slug import slugify

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
ORDER_FILE = "order.txt"
_SMALL_WORDS = {"a", "an", "and", "at", "but", "by", "for", "in", "of", "on", "or", "the", "than", "to"}


class FolderFetcher:
    """Hands over files from inside one folder, and nothing outside it."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def get_text(self, url: str) -> str:
        return self._path(url).read_text(encoding="utf-8")

    def get_file(self, url: str, *, max_bytes: int = 10 * 1024 * 1024) -> tuple[bytes, str | None]:
        path = self._path(url)
        if path.stat().st_size > max_bytes:
            raise ImportFetchError(f"{url} is larger than {max_bytes // (1024 * 1024)} MB")
        return path.read_bytes(), mimetypes.guess_type(path.name)[0]

    def _path(self, url: str) -> Path:
        path = (self.root / url).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            raise ImportFetchError(f"No file {url} in the folder")
        return path


def read_folder(root: Path) -> ImportPlan:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"Not a folder: {root}")
    plan = ImportPlan(source="folder", source_url=f"folder:{root.name}", site_title="")
    home = ImportPage(source_url="folder:/", path="/", title="Home", kind="home")
    for photo in _images(root):
        if "logo" in photo.name.lower():
            plan.notes.append(f"Left out {photo.name}: a logo is set under Site settings.")
            continue
        home.blocks.append(ImportBlock(type="image", image_url=photo.name, alt=piece_name(photo.stem).title))
    for folder in _ordered_folders(root):
        if any(folder.glob("*.txt")):
            page = _text_page(root, folder, plan)
            if page.kind == "home":
                home.blocks[:0] = page.blocks
            else:
                plan.pages.append(page)
        elif photos := _images(folder):
            plan.collections.append(_series(root, folder, photos))
        else:
            plan.notes.append(f"Left out {folder.name}: no photos or text in it.")
    if home.blocks:
        plan.pages.insert(0, home)
    return plan


def folder_title(name: str) -> str:
    """ "king_of_the_road" is "King of the Road"; "Unspoken_Series" is "Unspoken"."""
    words = name.replace("_", " ").replace("-", " ").split()
    if len(words) > 1 and words[-1].lower() == "series":
        words = words[:-1]
    return " ".join(
        word.lower() if index and word.lower() in _SMALL_WORDS else word[:1].upper() + word[1:]
        for index, word in enumerate(words)
    )


def _series(root: Path, folder: Path, photos: list[Path]) -> ImportCollection:
    title = folder_title(folder.name)
    path = f"/{slugify(title, fallback='series')}"
    products = []
    for order, photo in enumerate(photos):
        name = piece_name(photo.stem)
        products.append(ImportProduct(
            source_url=f"folder:{photo.relative_to(root)}", path=f"{path}/{slugify(name.title, fallback='piece')}",
            title=name.title, description=with_size("\n\n".join(name.details), name.size),
            image_urls=[str(photo.relative_to(root))], sort_order=order,
        ))
    return ImportCollection(source_url=f"folder:{folder.name}", path=path, title=title, products=products)


def _text_page(root: Path, folder: Path, plan: ImportPlan) -> ImportPage:
    title = folder_title(folder.name)
    kinds: dict[str, ImportPageKind] = {"home": "home", "contact": "contact"}
    kind = kinds.get(folder.name.lower(), "text")
    page = ImportPage(source_url=f"folder:{folder.name}", path="/" if kind == "home" else f"/{slugify(title, fallback='page')}",
                      title=title, kind=kind)
    for text_file in sorted(folder.glob("*.txt")):
        words = page_words(text_file.read_text(encoding="utf-8"), keep_emails=kind == "contact")
        page.blocks += words.blocks
        page.emails += words.emails
        if words.left_out:
            plan.notes.append(
                f"Left out {words.left_out} paragraph(s) of {folder.name}/{text_file.name} that looked like logins "
                "or passwords; remove them from the file."
            )
    page.blocks += [ImportBlock(type="image", image_url=str(photo.relative_to(root)), alt=title) for photo in _images(folder)]
    return page


def _images(folder: Path) -> list[Path]:
    return sorted(
        (path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES and not path.name.startswith(".")),
        key=lambda path: path.name.lower(),
    )


def _ordered_folders(root: Path) -> list[Path]:
    folders = sorted((path for path in root.iterdir() if path.is_dir() and not path.name.startswith(".")), key=lambda p: p.name.lower())
    order_file = root / ORDER_FILE
    if not order_file.is_file():
        return folders
    wanted = [line.strip().lower() for line in order_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    rank = {name: index for index, name in enumerate(wanted)}
    return sorted(folders, key=lambda folder: rank.get(folder.name.lower(), len(rank)))
