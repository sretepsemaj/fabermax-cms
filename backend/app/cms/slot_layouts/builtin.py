"""The layouts FaberMax ships: picked and filled by anyone, written by FaberMax.

A section using one stores the layout's key (slot_section.feature_split);
its HTML and CSS are filled in from here on every save, so a built-in
layout cannot be changed from outside, and improving one here reaches
each section the next time it is saved. Only "custom" layouts are written
by hand, and only by operators (services/cms_pages/_layouts.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.cms.slot_layouts.html import compile_layout

CUSTOM_LAYOUT = "slot_section.custom"


@dataclass(frozen=True)
class BuiltinLayout:
    key: str
    label: str
    description: str
    source: str
    css: str


FEATURE_SPLIT = BuiltinLayout(
    key="slot_section.feature_split",
    label="Feature: photo and story",
    description="A large photo beside a small label, a title, a few paragraphs and a button.",
    source="""<section class="feature">
  <img class="feature-photo" data-slot="photo" data-kind="image">
  <div class="feature-copy">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-1" data-slot="title" data-kind="text"></h2>
    <div class="fm-prose" data-slot="story" data-kind="rich_text"></div>
    <a class="fm-button" data-slot="action" data-kind="link"></a>
  </div>
</section>""",
    css=""":scope { padding-block: var(--site-space-6); }
.feature { display: grid; gap: var(--site-space-5); align-items: center; max-width: var(--site-container-width); margin-inline: auto; padding-inline: var(--site-space-page-gutter); }
.feature-photo { width: 100%; height: auto; border-radius: var(--site-radius-card); }
.feature-copy { display: grid; gap: var(--site-space-3); justify-items: start; }
@media (min-width: 64rem) { .feature { grid-template-columns: 1fr 1fr; } }""",
)

CARD_ROW = BuiltinLayout(
    key="slot_section.card_row",
    label="Cards in a row",
    description="A title and a short introduction, then cards side by side, each with a photo, a title and a few words.",
    source="""<section class="cards">
  <header class="cards-head">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="fm-grid" data-slot="cards" data-kind="list">
    <article class="fm-card">
      <img class="cards-photo" data-slot="photo" data-kind="image">
      <div class="fm-card-body">
        <h3 class="fm-card-title" data-slot="title" data-kind="text"></h3>
        <p class="fm-meta" data-slot="text" data-kind="text"></p>
        <a class="cards-link" data-slot="link" data-kind="link"></a>
      </div>
    </article>
  </div>
</section>""",
    css=""":scope { padding-block: var(--site-space-6); }
.cards { display: grid; gap: var(--site-space-5); max-width: var(--site-container-width); margin-inline: auto; padding-inline: var(--site-space-page-gutter); }
.cards-head { display: grid; gap: var(--site-space-2); max-width: 40rem; }
.cards-photo { width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: var(--site-radius-card); }
.cards-link { color: var(--site-color-text); text-decoration: underline; text-underline-offset: 0.25em; }""",
)

COLLECTION_SHOWCASE = BuiltinLayout(
    key="slot_section.collection_showcase",
    label="Showcase from a collection",
    description="A title, then pieces from one of your collections with their prices, kept up to date, and a link to see them all.",
    source="""<section class="showcase">
  <header class="showcase-head">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="fm-grid" data-slot="pieces" data-kind="collection">
    <article class="fm-card">
      <img class="showcase-photo" data-slot="image" data-kind="image">
      <div class="fm-card-body">
        <a class="fm-card-title showcase-title" data-slot="link" data-kind="link"></a>
        <p class="fm-price" data-slot="price" data-kind="text"></p>
      </div>
    </article>
  </div>
  <a class="fm-button showcase-all" data-slot="action" data-kind="link"></a>
</section>""",
    css=""":scope { padding-block: var(--site-space-6); }
.showcase { display: grid; gap: var(--site-space-5); max-width: var(--site-container-width); margin-inline: auto; padding-inline: var(--site-space-page-gutter); }
.showcase-head { display: grid; gap: var(--site-space-2); max-width: 40rem; }
.showcase-photo { width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: var(--site-radius-card); }
.showcase-title { color: var(--site-color-text); text-decoration: none; }
.showcase-title:hover { text-decoration: underline; text-underline-offset: 0.25em; }
.showcase-all { justify-self: start; }""",
)

BUILTIN_LAYOUTS: dict[str, BuiltinLayout] = {layout.key: layout for layout in (FEATURE_SPLIT, CARD_ROW, COLLECTION_SHOWCASE)}


def builtin_layout_list() -> list[dict[str, Any]]:
    """The built-in layouts with their slots, in the order the editor offers them."""
    return [
        {"key": layout.key, "label": layout.label, "description": layout.description,
         "source": layout.source, "css": layout.css, "slots": compile_layout(layout.source).slots}
        for layout in BUILTIN_LAYOUTS.values()
    ]
