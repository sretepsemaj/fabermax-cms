"""Packaged mechanical mirror of designs/picture-first/fonts.json; never validate reads."""
import json
import re
from importlib.resources import files

CATALOGUE = json.loads(files(__package__).joinpath("fonts.json").read_text(encoding="utf-8"))


def _normalized(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace('"', '').replace("'", '').strip().lower())


NAMES = {
    _normalized(name)
    for font in CATALOGUE
    for name in (font["key"], font["label"], font["stack"], font.get("family", ""),
                 font["stack"].split(",")[0], *font.get("aliases", []))
    if name
}


def check_changed_fonts(theme: dict, stored: dict) -> None:
    """Refuse only new choices, before any row mutation; retain historical values."""
    from fastapi import HTTPException

    previous = stored.get("fonts") or {}
    for role, value in (theme.get("fonts") or {}).items():
        if value is None or value == previous.get(role):
            continue
        if not isinstance(value, str) or _normalized(value) not in NAMES:
            raise HTTPException(status_code=422, detail=f"Unknown {role} font; choose a catalogue font")
