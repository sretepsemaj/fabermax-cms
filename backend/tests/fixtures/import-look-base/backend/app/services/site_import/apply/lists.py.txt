"""An artist's CV as one scene: several short titled lists in a row fold into one.

Old sites often keep a CV as a run of titled lists (Background, Honors,
Solo exhibitions, Collections...), each its own block, one line per entry.
Imported one block each, they make a long page of text with nothing to
look at. Three or more in a row become one Questions and answers section:
each title a line that opens its list when tapped, so the page stays short
and every entry is still there.
"""
from __future__ import annotations

from typing import Any

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.services.site_import.apply.outline_values import OutlineRefused, check_section

TEXT = "slot_section.text"
FOLDED = "slot_section.faq"
FOLDED_LOOK = "stacked"
# At least this many list blocks in a row fold into one.
MIN_RUN = 3
# A list: at least this many entries, each short.
MIN_ENTRIES = 3
MAX_ENTRY = 160


def _entries(body: str) -> list[str]:
    return [line.strip() for line in body.replace("\r\n", "\n").split("\n") if line.strip()]


def _list_block(section: dict[str, Any]) -> tuple[str, str] | None:
    """The title and body of a text section that is a titled list, else None."""
    if section.get("layout") != TEXT:
        return None
    values = (section.get("content") or {}).get("values") or {}
    title, body = str(values.get("title") or "").strip(), str(values.get("body") or "").strip()
    entries = _entries(body)
    if not title or len(entries) < MIN_ENTRIES or any(len(entry) > MAX_ENTRY for entry in entries):
        return None
    return title, body


def _fold(run: list[dict[str, Any]], blocks: list[tuple[str, str]]) -> dict[str, Any] | None:
    values = {"questions": [{"question": title, "answer": body} for title, body in blocks]}
    section_id = str(run[0]["id"])
    try:
        check_section(section_id, BUILTIN_LAYOUTS[FOLDED], FOLDED_LOOK, values, section_id)
    except OutlineRefused:
        return None
    return {"id": section_id, "type": "slot_section", "layout": FOLDED,
            "settings": {"variant": FOLDED_LOOK}, "content": {"values": values}}


def fold_lists(sections: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The sections with each run of MIN_RUN or more titled lists folded into one."""
    folded: list[dict[str, Any]] = []
    run: list[dict[str, Any]] = []
    blocks: list[tuple[str, str]] = []

    def close() -> None:
        made = _fold(run, blocks) if len(run) >= MIN_RUN else None
        folded.extend([made] if made else run)
        run.clear()
        blocks.clear()

    for section in sections:
        block = _list_block(section)
        if block is None:
            close()
            folded.append(section)
        else:
            run.append(section)
            blocks.append(block)
    close()
    return folded
