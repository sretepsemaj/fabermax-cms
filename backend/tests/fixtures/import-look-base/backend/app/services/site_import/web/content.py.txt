"""Content grouping with explicit decisions, rather than silently losing text."""
from __future__ import annotations

import re
from typing import Any

_NOISE = re.compile(r"^(?:\d*Share on (?:Facebook|Instagram|YouTube)|GET QUOTE|TAP TO CALL|CALL US|REQUEST (?:ROOF )?INSPECTION|Read More)$", re.IGNORECASE)


def clean_blocks(page: dict) -> tuple[list[dict], list[dict]]:
    blocks, decisions = [], []
    seen: set[tuple[str, str]] = set()
    for block in page["blocks"]:
        text = block.get("text", "").strip()
        key = (block["type"], text if block["type"] != "image" else block.get("image_url", ""))
        reason = ""
        if key in seen:
            reason = "Exact repeated block; first occurrence retained"
        elif text and (_NOISE.fullmatch(text) or ("Tap on" in text and "CALL" in text)):
            reason = "Repeated call/share control; no outgoing actions in the private review"
        seen.add(key)
        if reason:
            decisions.append({"block_id": block["id"], "reason": reason, "original": text})
        else:
            blocks.append(block)
    return blocks, decisions


def text_groups(blocks: list[dict], fallback: str) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = []
    heading = fallback
    words: list[str] = []
    refs: list[str] = []

    def flush() -> None:
        nonlocal words, refs
        if words or refs:
            groups.append({"title": heading, "body": "\n\n".join(words), "source_blocks": list(refs)})
        words, refs = [], []

    for block in blocks:
        if block["type"] == "heading":
            flush()
            heading = block["text"]
            refs.append(block["id"])
        elif block["type"] == "paragraph" and block["text"]:
            # Split long source paragraphs without dropping characters to meet
            # the section's 5000-character rich-text limit.
            remaining = block["text"]
            while remaining:
                part, remaining = remaining[:4500], remaining[4500:]
                if sum(len(w) + 2 for w in words) + len(part) > 4800:
                    flush()
                words.append(part)
                refs.append(block["id"])
    flush()
    return groups
