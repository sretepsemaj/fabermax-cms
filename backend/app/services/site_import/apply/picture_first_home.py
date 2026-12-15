"""Recognise linked Home doorways and place them using existing drawable slots."""
from __future__ import annotations

import re
from html import escape
from urllib.parse import urljoin, urlsplit

from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.squarespace.fidelity_structure import Structure
from app.utils.slug import slugify

_INSTRUCTION = re.compile(r"please\s+click\s+here", re.IGNORECASE)


_WORDS = {"heading", "paragraph"}


def _label(block: ImportBlock | None) -> str:
    """Words that can name the doorway below them: a heading or line with no link of its own."""
    if block is None or block.type not in _WORDS or _INSTRUCTION.search(block.text):
        return ""
    if any(node.tag == "a" for node in Structure(block.html).starts):
        return ""
    return block.text.strip(" ,;:—–-\n")


def _doorway(block: ImportBlock, base: str, before: ImportBlock | None = None) -> tuple[str, str] | None:
    """A linked "please click here", named by its own words or, when it has none, the line above it."""
    if block.type == "image" or not _INSTRUCTION.search(block.text):
        return None
    anchors = [node for node in Structure(block.html).starts if node.tag == "a" and node.attrs.get("href")]
    if not anchors:
        return None
    address = urljoin(base, anchors[0].attrs["href"])
    url = urlsplit(address)
    if url.scheme not in {"http", "https"} or not url.netloc or url.username or url.password:
        return None
    name = _INSTRUCTION.sub("", block.text).strip(" ,;:—–-\n") or _label(before)
    if not name:
        return None
    return (name.title() if name.isupper() else name), address


def doorways(home: ImportPage, collection_path: str, source_hosts: list[str]) -> tuple[ImportPage, list[ImportPage], list[dict[str, str]]]:
    """Only consume named linked instructions, photos and their following captions.

    Unknown words/unsupported parts remain on Home for the normal omission reporting.
    A following unlinked image still belongs to the most recent doorway.
    """
    def found(at: int) -> tuple[str, str] | None:
        return _doorway(home.blocks[at], home.source_url, home.blocks[at - 1] if at else None)

    if not any(found(at) for at in range(len(home.blocks))):
        return home, [], []
    internal = {urlsplit(home.source_url).netloc.lower().removeprefix("www."),
                *(host.lower().removeprefix("www.") for host in source_hosts)}
    blocks: list[ImportBlock] = []
    outside: dict[str, ImportPage] = {}
    advice = []
    active: tuple[str, str] | None = None
    index = 0
    while index < len(home.blocks):
        block = home.blocks[index]
        doorway = found(index)
        if doorway:
            # A name taken from the line above is part of the doorway, not words left on Home.
            if (index and blocks and blocks[-1] is home.blocks[index - 1]
                    and not _INSTRUCTION.sub("", block.text).strip(" ,;:—–-\n")):
                blocks.pop()
            active = doorway
            name, address = doorway
            destination = collection_path
            if urlsplit(address).netloc.lower().removeprefix("www.") not in internal:
                destination = "/" + slugify(name, fallback="website")
                if address not in outside:
                    outside[address] = ImportPage(source_url=home.source_url, path=destination, title=name, kind="text")
            advice.append({"page": home.path, "part": block.source_id or str(index),
                           "reason": f"link moved: {name} to {destination} ({address})",
                           "destination": destination, "source": address})
        elif block.type == "image" and active:
            title = active[0]
            if index + 1 < len(home.blocks):
                following = home.blocks[index + 1]
                if following.type in _WORDS and not found(index + 1) and not (
                        index + 2 < len(home.blocks) and found(index + 2)):
                    title = _INSTRUCTION.sub("", following.text).strip(" ,;:—–-\n")
                    index += 1
            photo = block.model_copy(deep=True)
            photo.source_data["title"] = title
            photo.href = ""
            blocks.append(photo)
            if active[1] in outside:
                outside[active[1]].blocks.extend([
                    photo.model_copy(deep=True),
                    ImportBlock(type="paragraph", text=title, html=escape(title)),
                ])
        else:
            blocks.append(block)
        index += 1
    for address, page in outside.items():
        page.blocks.append(ImportBlock(type="paragraph", text=page.title,
                                       html=f'<a href="{escape(address, quote=True)}">{escape(page.title)}</a>'))
    return home.model_copy(update={"blocks": blocks}), list(outside.values()), advice
