"""Ordered drawable story sections, documents, contact and explicit omissions."""
from __future__ import annotations

import re
from html import escape, unescape
from typing import Any
from urllib.parse import urljoin

from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.apply.descriptions import description_source
from app.services.site_import.apply.documents import page_documents
from app.services.site_import.apply.mapping import link_to
from app.services.site_import.apply.plain_text import plain_html
from app.services.site_import.apply.specs import ApplySpec, MediaSpec
from app.services.site_import.apply.text_chunks import TextLimitError, bounded_sections


def section(kind: str, values: dict[str, Any], index: int) -> dict[str, Any]:
    return {"id": f"import_{index}", "type": "slot_section", "layout": f"slot_section.{kind}",
            "content": {"values": values}}


def image(block: ImportBlock, page: ImportPage, spec: ApplySpec, *, home: bool = False) -> dict[str, str]:
    key = f"page:{page.path}:{len(spec.media)}"
    spec.media.append(MediaSpec(key=key, image_url=block.image_url or "", alt_text=block.alt,
                               description_source=description_source(block, page),
                               title=block.source_data.get("title") or block.alt,
                               media_role="home_image" if home else "contact_image" if page.kind == "contact" else "content_image"))
    return {"media": key}


def omit(spec: ApplySpec, page: ImportPage, reason: str, part: str) -> None:
    spec.not_moved.append({"page": page.path, "reason": f"not moved: {reason}", "part": part})


def story(page: ImportPage, spec: ApplySpec, email: str) -> dict[str, Any]:
    sections: list[dict[str, Any]] = []
    page_documents(page, spec)
    documents = {document.url: document for document in spec.documents}
    pending: dict[str, Any] = {}
    picture_count = 0
    contact_photo: dict[str, str] | None = None

    def flush() -> None:
        nonlocal pending
        if pending:
            kind = "feature_split" if "photo" in pending else "text"
            if kind == "text" and "title" in pending and "body" not in pending:
                pending["body"] = pending.pop("title")
            if kind == "feature_split" and "body" in pending:
                pending["story"] = pending.pop("body")
            sections.append(section(kind, pending, len(sections)))
        pending = {}

    def words(html: str, part: str) -> str:
        return plain_html(html, page.source_url, lambda address: omit(spec, page, f"link not moved: {address}", part))

    def append(value: str) -> None:
        if value:
            pending["body"] = "\n\n".join(filter(None, [pending.get("body", ""), value]))

    for index, block in enumerate(page.blocks):
        if block.type == "image":
            if page.kind == "contact":
                if contact_photo is None:
                    contact_photo = image(block, page, spec)
                else:
                    omit(spec, page, "more than one contact picture", str(index))
                continue
            # A source heading immediately before a picture belongs to that
            # picture's story, not an undrawable heading-only section.
            if set(pending) != {"title"}:
                flush()
            picture_count += 1
            if picture_count <= 4:
                pending["photo"] = image(block, page, spec)
            else:
                omit(spec, page, "more than four pictures on a page", block.source_id or str(index))
            continue
        # Split document links in place, including words before/between/after them.
        # The HTML reader has already reduced anchors to this safe attribute shape.
        anchors = list(re.finditer(r'<a href="([^"]*)">(.*?)</a>', block.html, re.DOTALL))
        anchors = [match for match in anchors if urljoin(page.source_url, unescape(match[1])) in documents]
        if anchors:
            cursor = 0
            for match in anchors:
                before = block.html[cursor:match.start()]
                append(words(before, str(index)))
                flush()
                document = documents[urljoin(page.source_url, unescape(match[1]))]
                label = unescape(re.sub("<[^>]+>", "", match[2]))
                ref = {"document": document.key, "label": label}
                if sections and sections[-1]["layout"] == "slot_section.link_list":
                    sections[-1]["content"]["values"]["links"].append({"link": ref})
                else:
                    sections.append(section("link_list", {"title": page.title, "links": [{"link": ref}]}, len(sections)))
                cursor = match.end()
            after = block.html[cursor:]
            append(words(after, str(index)))
            continue
        if block.type == "heading":
            if "title" in pending or "body" in pending:
                flush()
            if "<a " not in block.html:
                pending["title"] = block.text
                continue
        append(words(block.html or escape(block.text), str(index)))
    flush()
    if page.kind == "contact":
        visit: dict[str, Any] = {}
        if contact_photo:
            visit["photo"] = contact_photo
        if email:
            visit["email"] = link_to(email, "mailto:" + email)
        else:
            spec.notes.append(f"{page.path}: no source email; supply --contact-email.")
        sections.append(section("contact_visit", visit, len(sections)))
    try:
        bounded = bounded_sections(sections)
    except TextLimitError as exc:
        exc.page = page.path
        raise
    return {"schema": "page.sections.v1", "sections": bounded}
