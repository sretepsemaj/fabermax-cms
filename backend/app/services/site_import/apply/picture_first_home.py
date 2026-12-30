"""Named click-instruction Home doorways; ordinary slideshows are not doorways."""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlsplit

from app.schemas.page_content.slot_section import check_doors
from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.apply.mapping import link_to
from app.services.site_import.apply.picture_first_content import image, section
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.squarespace.fidelity_structure import Structure

_INSTRUCTION = re.compile(r"please\s+click\s+here", re.IGNORECASE)
_WORDS = {"heading", "paragraph"}


def _label(block: ImportBlock | None) -> str:
    if block is None or block.type not in _WORDS or _INSTRUCTION.search(block.text):
        return ""
    if any(node.tag == "a" for node in Structure(block.html).starts):
        return ""
    return block.text.strip(" ,;:—–-\n")


def _doorway(block: ImportBlock, base: str, before: ImportBlock | None = None) -> tuple[str, str] | None:
    if block.type not in _WORDS or not _INSTRUCTION.search(block.text):
        return None
    anchors = [node for node in Structure(block.html).starts if node.tag == "a" and node.attrs.get("href")]
    name = _INSTRUCTION.sub("", block.text).strip(" ,;:—–-\n") or _label(before)
    if len(anchors) != 1 or not name:
        return None
    address = anchors[0].attrs["href"]
    try:
        address = urljoin(base, address) if not re.search(r"[\s\\]", address) else address
    except ValueError:
        pass  # Keep the original invalid address for the explicit omission below.
    return name.title(), address


def doorways(home: ImportPage, spec: ApplySpec, joined: set[str], collection_path: str,
             collection_title: str) -> list[dict] | None:
    """Use original blocks for description identity; never upload extra doorway pictures."""
    if any(block.type == "image" and block.source_data.get("door") for block in home.blocks):
        return _marked_doors(home, spec)
    found = {i: door for i, block in enumerate(home.blocks)
             if (door := _doorway(block, home.source_url, home.blocks[i - 1] if i else None))}
    if not found:
        return None
    internal = {urlsplit(home.source_url).netloc.lower().removeprefix("www."),
                *(host.lower().removeprefix("www.") for host in spec.source_hosts)}
    names = {i - 1 for i in found if i and not _INSTRUCTION.sub("", home.blocks[i].text).strip(" ,;:—–-\n")}
    doors: list[dict] = []
    active: dict | None = None
    for i, block in enumerate(home.blocks):
        if i in names:
            continue
        if i in found:
            title, address = found[i]
            try:
                if re.search(r"[\s\\]", address):
                    raise ValueError("whitespace or backslash in destination")
                url = urlsplit(address)
            except ValueError as exc:
                spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                       "reason": f"not moved: unsafe doorway destination ({exc})", "source": address, "text": title})
                active = None
                continue
            if url.netloc.lower().removeprefix("www.") in internal:
                path = url.path.rstrip("/") or "/"
                target = spec.destinations.get(path)
                if target is None:
                    spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                           "reason": "not moved: unmappable doorway destination", "source": address, "text": title})
                    active = None
                    continue
                if path in joined:
                    target, label = collection_path, f"See the {collection_title.lower()}"
                else:
                    label = f"See {title}"
            else:
                # Only change the scheme, never fetch or follow the outside website.
                target = url._replace(scheme="https").geturl() if url.scheme == "http" else address
                label = f"Visit {title}"
            active = {"title": title, "action": link_to(label, target)}
            # The schema's exact safe-link rule also governs import destinations.
            try:
                check_doors({"doors": [{**active, "photo": {"source": "path", "path": "/pending", "alt": "pending"}}]})
            except ValueError as exc:
                spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                       "reason": f"not moved: unsafe doorway destination ({exc})", "source": address, "text": title})
                active = None
                continue
            doors.append(active)
            spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                   "reason": f"link moved: {title} to {target} ({address})",
                                   "source": address, "destination": target})
        elif block.type == "image" and active is not None and "photo" not in active:
            active["photo"] = image(block, home, spec, home=True)
            if block.source_path:
                spec.destinations[block.source_path] = "/"
            caption = block.source_data.get("title")
            if caption:
                spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                       "reason": "not moved: doorway picture caption", "text": str(caption)})
        else:
            text = block.text or block.source_data.get("title") or block.alt or block.image_url or ""
            spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                   "reason": "not moved: additional doorway picture" if block.type == "image" else "not moved: Home words have no drawable slot",
                                   "text": str(text)})
    if any("photo" not in door for door in doors):
        raise ValueError(f"{home.path}: named doorway has no picture")
    return [section("doorways", {"doors": doors}, 0)] if doors else []


def _marked_doors(home: ImportPage, spec: ApplySpec) -> list[dict]:
    """Doors a reader marked on Home's own pictures (a FaberMax Home's picture tiles), in order.

    Each marked picture is a door: its title, button words and site address come from the
    mark; the rest of Home is reported as not moved, as for doors found from words.
    """
    doors: list[dict] = []
    for i, block in enumerate(home.blocks):
        door = block.source_data.get("door") if block.type == "image" else None
        if not door:
            text = block.text or block.alt or block.image_url or ""
            spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                   "reason": "not moved: additional doorway picture" if block.type == "image" else "not moved: Home words have no drawable slot",
                                   "text": str(text)})
            continue
        target = spec.destinations.get(door["href"]) or door["href"]
        active = {"title": door["title"], "action": link_to(door.get("label") or f"See {door['title']}", target)}
        try:
            check_doors({"doors": [{**active, "photo": {"source": "path", "path": "/pending", "alt": "pending"}}]})
        except ValueError as exc:
            spec.not_moved.append({"page": home.path, "part": block.source_id or str(i),
                                   "reason": f"not moved: unsafe doorway destination ({exc})", "source": door["href"], "text": door["title"]})
            continue
        active["photo"] = image(block, home, spec, home=True)
        doors.append(active)
    return [section("doorways", {"doors": doors}, 0)] if doors else []
