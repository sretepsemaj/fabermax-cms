"""The words of an old page, as a starter's templates take them.

Paragraphs without the lines that were only a button's words, grouped
under their headings, and cut to fit the fields that hold them.
"""
from __future__ import annotations

import re

from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.apply.specs import ApplySpec

# Lines that were a button or link label on the old page, not words to read.
_LINK_LABEL = re.compile(r"\b(click|tap) here\b|\bread more\b|\blearn more\b", re.IGNORECASE)


def reading_paragraphs(blocks: list[ImportBlock]) -> list[str]:
    """The words to read: paragraphs, without lines that were only a link's label ("PLEASE CLICK HERE")."""
    return [block.text for block in blocks if block.type == "paragraph" and block.text and not is_label(block.text)]


def is_label(text: str) -> bool:
    brief = len(text) < 60
    return brief and (bool(_LINK_LABEL.search(text)) or (text.isupper() and len(text.split()) <= 6))


def text_chunks(page: ImportPage, links: frozenset[str] = frozenset()) -> list[tuple[str, list[str]]]:
    """The page's text as (heading, paragraphs), in order; text before the first heading has none.

    Lines that are only the words of one of `links` are left out: the links are shown on their own.
    """
    chunks: list[tuple[str, list[str]]] = []
    heading, paragraphs = "", []
    for block in page.blocks:
        if block.text in links:
            continue
        if block.type == "heading":
            if heading or paragraphs:
                chunks.append((heading, paragraphs))
            heading, paragraphs = block.text, []
        elif block.type == "paragraph" and block.text and not is_label(block.text):
            paragraphs.append(block.text)
    if heading or paragraphs:
        chunks.append((heading, paragraphs))
    return chunks


def fit_chunks(chunks: list[tuple[str, list[str]]], limit: int = 4800) -> list[tuple[str, list[str]]]:
    """Chunks whose text fits one field: a long one goes on in further chunks without a heading."""
    fitted: list[tuple[str, list[str]]] = []
    for heading, paragraphs in chunks:
        part: list[str] = []
        for paragraph in paragraphs:
            if part and len("\n\n".join([*part, paragraph])) > limit:
                fitted.append((heading, part))
                heading, part = "", []
            part.append(paragraph)
        fitted.append((heading, part))
    return fitted


def shorten(text: str, limit: int, spec: ApplySpec, where: str) -> str:
    """Text that fits a field: cut at the last sentence (or word) before the limit, and noted for the review."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    shortened = cut[: end + 1] if end > limit // 2 else cut.rsplit(" ", 1)[0] + "…"
    spec.notes.append(f"{where}: the text was longer than the field holds and was shortened; check it.")
    return shortened
