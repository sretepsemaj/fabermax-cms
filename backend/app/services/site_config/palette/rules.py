"""What a palette must pass before it is stored: seven hex codes, readable words."""
from __future__ import annotations

from typing import Any

from app.schemas.api_response import ApiErrorDetail
from app.schemas.site_config import PALETTE_COLOR_KEYS
from app.services.errors import DomainError
from app.services.site_config.palette.contrast import contrast, normalize_hex
from app.services.site_config.palette.derive import READABLE
from app.services.site_config.palette.ready import READY_PALETTE_KEYS

_NAMES = {
    "background": "Background",
    "surface": "Surface",
    "text": "Text",
    "soft_text": "Soft text",
    "brand": "Brand",
    "accent": "Accent",
    "dark": "Dark",
}

# Words, then what they sit on. Words on Brand, Accent and Dark are picked to read
# (derive.worked_out_colors), so only the owner's own pairs can fail.
_PAIRS = (("text", "background"), ("text", "surface"), ("soft_text", "background"))


def _detail(key: str, message: str, kind: str) -> ApiErrorDetail:
    return ApiErrorDetail(loc=["body", "theme", "colors", "palette", key], msg=message, type=kind)


def palette_problems(palette: dict[str, Any]) -> list[ApiErrorDetail]:
    problems = [
        _detail(key, f"{_NAMES[key]} must be a color code like #1e40af.", "palette_color")
        for key in PALETTE_COLOR_KEYS
        if normalize_hex(palette.get(key)) is None
    ]
    if problems:
        return problems
    for words, ground in _PAIRS:
        ratio = contrast(str(normalize_hex(palette[words])), str(normalize_hex(palette[ground])))
        if ratio < READABLE:
            problems.append(_detail(
                words,
                f"{_NAMES[words]} is hard to read on {_NAMES[ground]} ({ratio:.1f} to 1; it needs {READABLE:g}).",
                "palette_contrast",
            ))
    return problems


def check_palette(palette: dict[str, Any]) -> None:
    """Raises when a palette would be stored with a missing color or unreadable words.
    A palette whose source is "site_colors" is not stored, so it is not checked."""
    if palette.get("source") == "site_colors":
        return
    problems = palette_problems(palette)
    if palette.get("source") == "ready" and palette.get("ready_key") not in READY_PALETTE_KEYS:
        problems.append(_detail("ready_key", "That ready palette does not exist.", "palette_ready_key"))
    if problems:
        raise DomainError(
            code="PALETTE_UNREADABLE",
            message=problems[0].msg,
            status_code=422,
            details=problems,
        )
