"""The slot section: a layout with named slots, its CSS, and the values in its slots.

On every save the layout is compiled into a tree and its CSS checked and
scoped to the section (app/cms/slot_layouts); the tree, the slot list and
the scoped CSS are worked out here, so whatever a client sends for them is
replaced. The site draws the tree; no stored HTML is ever pasted into a page.
"""
from __future__ import annotations

import re
from typing import Any, Literal
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, CUSTOM_LAYOUT
from app.cms.slot_layouts.css import MAX_CSS, scoped_css
from app.cms.slot_layouts.headings import heading_tree
from app.cms.slot_layouts.html import MAX_SOURCE, compile_layout
from app.schemas.story_colors import story_hex

from ._common import SectionBase, StrictModel

_SECTION_ID = re.compile(r"[A-Za-z0-9_-]{1,80}")


SlotLayoutKey = Literal[
    "slot_section.custom",
    "slot_section.hero",
    "slot_section.piece_banner",
    "slot_section.feature_split",
    "slot_section.scroll_story",
    "slot_section.text",
    "slot_section.card_row",
    "slot_section.collection_showcase",
    "slot_section.moving_gallery",
    "slot_section.scroll_collection",
    "slot_section.gallery_strip",
    "slot_section.doorways",
    "slot_section.quote",
    "slot_section.testimonials",
    "slot_section.faq",
    "slot_section.link_list",
    "slot_section.call_to_action",
    "slot_section.contact_visit",
    "slot_section.collections",
    "slot_section.featured_piece",
    "slot_section.process",
    "slot_section.commissions",
    "slot_section.service_overview",
    "slot_section.process_overview",
    "slot_section.enquiry_intro",
    "slot_section.picture_scenes",
]


def check_doors(values: dict[str, Any]) -> None:
    """Validate raw editable values before compilation can discard anything. @clause DES-HOM-2"""
    if set(values) != {"doors"}:
        raise ValueError("Doorways needs only a doors list")
    doors = values["doors"]
    if not isinstance(doors, list) or not 1 <= len(doors) <= 4:
        raise ValueError("Doorways needs one to four complete doors")
    for door in doors:
        if not isinstance(door, dict) or set(door) != {"photo", "title", "action"}:
            raise ValueError("Each door needs a photo, title and action")
        photo, action = door["photo"], door["action"]
        if not isinstance(photo, dict) or set(photo) - {"source", "path", "alt", "thumb_path", "shape", "link"}:
            raise ValueError("Invalid door photo fields")
        if photo.get("source") != "path" or photo.get("shape", "natural") != "natural" or photo.get("link") is not None:
            raise ValueError("A door photo uses a path, with no crop or separate link")
        if not isinstance(action, dict) or set(action) - {"label", "href", "target_type", "page_id"}:
            raise ValueError("Invalid door action fields")
        for value in [photo.get("path"), photo.get("alt"), door["title"], action.get("label"), action.get("href")]:
            if not isinstance(value, str) or not value.strip():
                raise ValueError("Each door needs a picture path, explicit alt, title, button words and destination")
        href = action["href"]
        path = bool(re.fullmatch(r"/(?:[A-Za-z0-9_~.\-]+/)*[A-Za-z0-9_~.\-]+/?", href) or href == "/") and all(p not in {".", ".."} for p in href.split("/"))
        external = False
        if re.fullmatch(r"https://[^\s\\]+", href, re.IGNORECASE):
            try:
                url = urlsplit(href)
                external = bool(url.hostname) and not url.username and not url.password
                _ = url.port
            except ValueError:
                pass
        if not path and not external:
            raise ValueError("Door destination must be a safe site path or absolute https URL")


class SlotSectionContent(StrictModel):
    # Written by hand for a custom layout; filled in from the built-in one otherwise.
    source: str = Field("", max_length=MAX_SOURCE)
    css: str = Field("", max_length=MAX_CSS)
    values: dict[str, Any] = Field(default_factory=dict)
    # Worked out from source and css on every save.
    tree: list[dict[str, Any]] = Field(default_factory=list)
    slots: list[dict[str, Any]] = Field(default_factory=list)
    scoped_css: str = ""

    @field_validator("source", "css")
    @classmethod
    def strip_ends(cls, value: str) -> str:
        # A text box drops a leading line break; trimming keeps a saved layout unchanged.
        return value.strip()


class SlotSection(SectionBase):
    type: Literal["slot_section"]
    layout: SlotLayoutKey
    content: SlotSectionContent

    @model_validator(mode="after")
    def compile_layout(self) -> SlotSection:
        if not _SECTION_ID.fullmatch(self.id):
            raise ValueError("a slot section's id is letters, digits, - and _ only")
        if self.layout == "slot_section.feature_split":
            # Same as site is absence, not a stored default. @clause DES-CRD-2, DES-CRD-3
            if "words_color" in self.settings:
                self.settings["words_color"] = story_hex(self.settings["words_color"])
            for key, choices in (("picture_size", ("half", "larger")), ("picture_side", ("left", "right")),
                                 ("words_align", ("left", "center")), ("words_size", ("smaller", "normal", "larger"))):
                if key in self.settings and self.settings[key] not in choices:
                    raise ValueError(f"{key} must be {' or '.join(choices)}")
        if self.layout == "slot_section.doorways":
            check_doors(self.content.values)
        builtin = BUILTIN_LAYOUTS.get(self.layout)
        variant = self.settings.get("variant")
        self.settings = {name: value for name, value in self.settings.items() if name != "variant"}
        if builtin is not None:
            # A built-in layout is always the one FaberMax ships, whatever was sent.
            self.content.source, self.content.css = builtin.source, builtin.css
            # A look it does not have (or no longer has) is its default look.
            known = {item.key for item in builtin.variants}
            self.settings["variant"] = variant if variant in known else builtin.default_variant
        elif self.layout == CUSTOM_LAYOUT and not self.content.source:
            raise ValueError("a custom layout needs its HTML")
        anchor = self.settings.get("anchor")
        if anchor is not None and (not isinstance(anchor, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", anchor)):
            raise ValueError("anchor must be a lowercase name of at most 64 letters, digits, underscores or hyphens")
        nav_label = self.settings.get("nav_label")
        if nav_label is not None and (not anchor or not isinstance(nav_label, str) or not 1 <= len(nav_label.strip()) <= 60):
            raise ValueError("nav_label needs an anchor and between 1 and 60 characters")
        if isinstance(nav_label, str):
            self.settings["nav_label"] = nav_label.strip()
        if "transition" in self.settings and self.settings["transition"] not in ("none", "scene"):
            raise ValueError("transition must be none or scene")
        heading_level = self.settings.get("heading_level")
        if heading_level is not None and heading_level not in ("h1", "h2"):
            raise ValueError("heading_level must be h1 or h2")
        compiled = compile_layout(self.content.source)
        self.content.tree = heading_tree(compiled.tree, heading_level)
        self.content.slots = compiled.slots
        self.content.scoped_css = scoped_css(self.content.css, f'[data-slot-section="{self.id}"]')
        # Other layouts intentionally drop stale slots after a layout change.
        # Contact is strict: even an empty unknown field must be refused on save.
        known = {slot["name"] for slot in compiled.slots}
        values = self.content.values if self.layout == "slot_section.contact_visit" else {
            name: value for name, value in self.content.values.items() if name in known
        }
        # A built-in layout's card names the fields in messages ("Card link" rather than "Link").
        # The value checker uses the shared SectionAction/SectionImage models.
        # Resolve it at validation time, not while the schema package is loading.
        from app.cms.slot_layouts.values import check_values

        self.content.values = check_values(values, compiled.slots, builtin.field_label if builtin is not None else None)
        if self.layout == "slot_section.contact_visit":
            # Contact destinations have a meaning beyond the shared safe-link kind.
            for field, pattern in (
                ("email", (r"mailto:[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
                           r"@(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?")),
                ("phone", r"tel:\+?[0-9][0-9().-]*"),
            ):
                link = self.content.values.get(field)
                if link is not None and not re.fullmatch(pattern, link["href"], re.IGNORECASE):
                    raise ValueError(f"{field}: use a valid {'mailto email' if field == 'email' else 'tel phone'} destination")
        return self
