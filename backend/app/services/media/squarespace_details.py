"""Parse saved gallery detail text without editorial normalization."""
from __future__ import annotations

import re
from html import unescape
from typing import TypedDict


class Details(TypedDict):
    size: str | None
    price: str | None
    materials: list[str]
    description: str


def parse_details(body: str) -> Details | None:
    lines = [unescape(re.sub(r"<[^>]*>", "", line)).replace("\xa0", " ").strip()
             for line in re.split(r"</p\s*>|<br\s*/?>", body, flags=re.IGNORECASE)]
    lines = [line for line in lines if line]
    if not lines:
        return None
    result: Details = {"size": None, "price": None, "materials": [], "description": ""}
    # Only the one-line shape uses commas as field delimiters.
    if len(lines) == 1 and re.search(r',\s*\$', lines[0]):
        fields = [field.strip() for field in lines[0].split(',')]
        result.update(size=fields[0] or None, price=fields[1] or None,
                      materials=[fields[2]] if len(fields) > 2 and fields[2] else [],
                      description=', '.join(fields[3:]))
        return result
    for line in lines:
        if '$' in line:
            result['price'] = line
        elif re.search(r'\binches\b|\d+(?:\.\d+)?\s*["″]?\s*x\s*\d', line, re.IGNORECASE):
            result['size'] = line
        else:
            result['materials'].append(line)
    return result
