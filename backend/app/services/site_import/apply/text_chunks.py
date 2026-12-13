"""Bound serialized rich text without cutting words, entities or inline elements."""
from __future__ import annotations

import re
from html import escape
from typing import Any

from app.cms.slot_layouts.values import MAX_RICH_TEXT, MAX_TEXT
from app.services.site_import.squarespace.fidelity_structure import Node, Structure

_INLINE = {"a", "strong", "em", "b", "i", "u", "sup", "sub"}


def opening(node: Node) -> str:
    if node.tag == "a":
        return f'<a href="{escape(node.attrs.get("href", ""), quote=True)}">'
    return f"<{node.tag}>"


def serialize(node: Node | str) -> str:
    if isinstance(node, str):
        return escape(node)
    if node.tag == "br":
        return "<br>"
    return opening(node) + "".join(serialize(child) for child in node.children) + f"</{node.tag}>"


def _paragraph_chunks(node: Node, limit: int) -> list[str]:
    # Each word may cross inline elements. Keep its fragments together and
    # re-open only the formatting/anchor active at a chunk boundary.
    words: list[list[tuple[str | None, tuple[Node, ...]]]] = []
    current: list[tuple[str | None, tuple[Node, ...]]] = []

    def walk(value: Node | str, stack: tuple[Node, ...] = ()) -> None:
        nonlocal current
        if isinstance(value, str):
            for token in re.findall(r"\s+|\S+", value):
                if token.isspace():
                    if current:
                        words.append(current)
                        current = []
                else:
                    current.append((token, stack))
        elif value.tag == "br":
            if current:
                words.append(current)
                current = []
            current.append((None, stack))
        else:
            for child in value.children:
                walk(child, (*stack, value) if value.tag in _INLINE else stack)

    for child in node.children:
        walk(child)
    if current:
        words.append(current)

    def render(group: list[list[tuple[str | None, tuple[Node, ...]]]]) -> str:
        result = opening(node)
        active: tuple[Node, ...] = ()
        for index, word in enumerate(group):
            for fragment_index, (fragment, stack) in enumerate(word):
                common = 0
                while common < min(len(active), len(stack)) and active[common] is stack[common]:
                    common += 1
                result += "".join(f"</{item.tag}>" for item in reversed(active[common:]))
                if index and fragment_index == 0:
                    result += " "
                result += "".join(opening(item) for item in stack[common:])
                result += "<br>" if fragment is None else escape(fragment)
                active = stack
        return result + "".join(f"</{item.tag}>" for item in reversed(active)) + f"</{node.tag}>"

    chunks = []
    start = 0
    while start < len(words):
        end, sentence_end = start, start
        while end < len(words) and len(render(words[start:end + 1])) <= limit:
            end += 1
            plain = "".join(fragment or "" for fragment, _ in words[end - 1])
            if re.search(r'[.!?][\"\u201d\u2019\')]*$', plain):
                sentence_end = end
        if end == start:
            raise ValueError("A whole word and its rich-text markup exceed the text field limit")
        if end < len(words) and sentence_end > start:
            end = sentence_end
        chunks.append(render(words[start:end]))
        start = end
    return chunks


def split_rich_text(value: str, limit: int) -> list[str]:
    if len(value) <= limit:
        return [value] if value else []
    root = Structure(value).root
    paragraphs: list[str] = []
    for child in root.children:
        if isinstance(child, str):
            if not child.strip():
                continue
            child = Node("p", children=[child])
        rendered = serialize(child)
        paragraphs.extend([rendered] if len(rendered) <= limit else _paragraph_chunks(child, limit))
    result: list[str] = []
    for paragraph in paragraphs:
        if result and len(result[-1]) + len(paragraph) <= limit:
            result[-1] += paragraph
        else:
            result.append(paragraph)
    return result


def bounded_sections(sections: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep the first section's picture and heading; spill only its following words."""
    result = []
    for section in sections:
        original = section["content"]["values"]
        if section["layout"] == "slot_section.picture_scenes" and set(original) == {"sections"}:
            # Recheck the actual serialized body after stored-link rewriting.
            scenes = original["sections"]
            if all(set(scene) == {"image", "body"} for scene in scenes):
                for index, scene in enumerate(scenes):
                    result.extend(bounded_sections([{**section, "id": section["id"] if len(scenes) == 1 else f'{section["id"]}_{index}',
                        "layout": "slot_section.feature_split", "content": {"values": {"photo": scene["image"], "story": scene["body"]}}}]))
                continue
        if section["layout"] not in {"slot_section.text", "slot_section.feature_split"}:
            result.append(section)
            continue
        values = dict(section["content"]["values"])
        field = "story" if section["layout"] == "slot_section.feature_split" else "body"
        body = values.pop(field, "")
        if len(values.get("title", "")) > MAX_TEXT:
            body = f'<h2>{escape(values.pop("title"))}</h2>' + body
        chunks = split_rich_text(body, MAX_RICH_TEXT)
        if field == "story" and not values.get("title"):
            # Picture scenes allow an absent heading, but their body is a text
            # slot (300), not rich_text (5000). Do not invent a visible title.
            first = chunks.pop(0) if chunks and len(chunks[0]) <= MAX_TEXT else "<p></p>"
            result.append({**section, "layout": "slot_section.picture_scenes",
                           "content": {"values": {"sections": [{"image": values["photo"], "body": first}]}}})
            overflow = chunks
        else:
            if chunks:
                values[field] = chunks[0]
            result.append({**section, "content": {"values": values}})
            overflow = chunks[1:]
        for index, chunk in enumerate(overflow, 1):
            result.append({"id": f'{section["id"]}_spill_{index}', "type": "slot_section",
                           "layout": "slot_section.text", "content": {"values": {"body": chunk}}})
    return result
