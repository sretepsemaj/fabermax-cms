"""Source SEO is plain prose, not a builder's address or filename placeholder."""
from __future__ import annotations

import re
from html.parser import HTMLParser


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def words(value: str) -> str:
    reader = _Text()
    reader.feed(value)
    return " ".join(" ".join(reader.parts).split())


def prose(value: str) -> str:
    value = words(value)
    if len(value.split()) < 2 or re.search(r"\w+://|www\.|@|^[/\\]|\.[a-z0-9]{1,8}$", value, re.IGNORECASE):
        return ""
    return value


def source_words(*values: object) -> str:
    """Try meaningful equivalents before retaining an unusable source placeholder."""
    strings = [value for value in values if isinstance(value, str)]
    return next((text for value in strings if (text := prose(value))), next(iter(strings), ""))
