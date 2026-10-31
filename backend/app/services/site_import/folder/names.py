"""A piece's name, size and medium, read from its photo's file name.

Artists name their files the way they label their work:
"The_Perfect_Aim_of_Fate30x30_1780.jpeg" is the title, the size in inches
and the price. The title keeps the artist's own words; the size and medium
go to the description; numbers after the size are prices and are dropped,
since the folder import shows no prices. macOS stores "/" in a file name as
":", so "US:Mexico" is "US/Mexico".
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_NUMBER = r"\d+(?:\.\d+)?"
_SIZE = re.compile(rf"(?P<a>{_NUMBER})\s*x\s*(?P<b>{_NUMBER})(?:\s*x\s*(?P<c>{_NUMBER}))?", re.IGNORECASE)
_MEDIUM = re.compile(r"\b(?:mixed\s*media|mm)\b", re.IGNORECASE)
# A price, and the words that name which price it is ("Grouping 2890 individual 460").
_PRICE = re.compile(r"\b(?:(?:grouping|individual|each)\s+)?\d{3,}\b.*$", re.IGNORECASE)
_COUNT = re.compile(r"\s(?P<count>\d{1,2})$")


@dataclass(frozen=True)
class PieceName:
    title: str
    size: str | None = None
    details: tuple[str, ...] = ()


def piece_name(stem: str) -> PieceName:
    text = re.sub(r"-\d$", "", stem.strip())  # "Embers-1": a second copy of the file
    text = re.sub(r"(?<=\d)_5(?=x)", ".5", text, flags=re.IGNORECASE)  # "4_5x30" is 4.5 by 30
    text = text.replace(":", "/").replace("_", " ")
    text = re.sub(r"\s*-\s*", " – ", text)
    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)  # "EmbersMixedMedia"
    text = re.sub(r"(?<=[A-Za-z]{2})(?=\d)", " ", text)  # "Fate30x30"
    text = re.sub(r"(?<=\d)(?=[A-Za-z]{2})", " ", text)  # "16panels"
    text = re.sub(r"\s+", " ", text).strip()
    medium = bool(_MEDIUM.search(text))
    text = _MEDIUM.sub("", text)
    match = _SIZE.search(text)
    if match is None:
        title = _tidy(_PRICE.sub("", text))
        return PieceName(title=_capital(title), details=("Mixed media",) if medium else ())
    title = _tidy(text[: match.start()])
    rest = _tidy(_PRICE.sub("", text[match.end():]))
    details: list[str] = []
    if medium:
        details.append("Mixed media")
    count = _COUNT.search(title)
    if count and rest.lower().startswith("panel"):
        title = _tidy(title[: count.start()])
        details.append(f"{count.group('count')} panels, each {_size(match)}")
        return PieceName(title=_capital(title), details=tuple(details))
    if rest:
        details.append(_capital(_SIZE.sub(_sides, rest)))
    return PieceName(title=_capital(title), size=_size(match), details=tuple(details))


def _sides(match: re.Match[str]) -> str:
    return " × ".join(side for side in match.group("a", "b", "c") if side)


def _size(match: re.Match[str]) -> str:
    return f"{_sides(match)} inches"


def _tidy(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip(" –-,:/")


def _capital(text: str) -> str:
    return text[:1].upper() + text[1:]
