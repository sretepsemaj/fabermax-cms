"""The section builder's contract: what it is told, and the shape it answers in.

The design system (components, theme variables, layout rules) is the same
for every call, so it sits in the system prompt, ahead of anything that
changes; the model provider can then reuse it between calls at a lower
price. What changes per call (the request, the content, the style guide)
is the model input. See orion/workflows/section-builder.md.
"""
from __future__ import annotations

from typing import Any

from app.cms.slot_layouts.css import PROPERTIES

# The fm-* classes in frontend/src/styles/components.css, with what each is for.
COMPONENTS: dict[str, str] = {
    "fm-display": "the largest heading, one per page at most",
    "fm-heading-1": "a section's main heading",
    "fm-heading-2": "a section heading",
    "fm-heading-3": "a smaller heading",
    "fm-heading-4": "the smallest heading",
    "fm-eyebrow": "a short uppercase label above a heading",
    "fm-lead": "an introduction, larger and muted",
    "fm-prose": "paragraphs of text, at a readable width",
    "fm-text-small": "small text size only",
    "fm-text-body": "body text size only",
    "fm-text-lead": "lead text size only",
    "fm-quote": "a quotation that leads a section",
    "fm-meta": "small muted details, such as materials or a date",
    "fm-price": "a price",
    "fm-button": "the site's button, on a link slot",
    "fm-tabs": "a row of links that pick one of several pages",
    "fm-grid": "a grid of cards: one column on phones, two, then three",
    "fm-card": "a piece, a person or a step: a picture and a few lines under it",
    "fm-card-body": "the lines under a card's picture",
    "fm-card-title": "a card's title",
    "fm-card-link": "on a card's one main link: the whole card (photo, words) opens it",
    "fm-image-frame": "a frame that shows a photo whole, never cropped",
    "fm-reveal": "rises gently into place as it scrolls into view; on a section's main parts, not every element",
    "fm-in-turn": "on a list or grid whose items have fm-reveal: the items arrive one after another",
    "fm-enter": "arrives as the page opens, for the parts of a section at the top of a page; fm-enter-late a beat after",
    "fm-enter-late": "with fm-enter: arrives a beat after the rest",
    "fm-drift": "on a large photo in a frame that hides overflow: drifts slower than the page when the site is lively",
    "fm-zoom": "on a card's photo: sets the pace of a hover zoom (CSS: transform: scale(var(--site-motion-zoom)) on hover)",
    "fm-marquee-frame": "a full-width frame around a row that drifts: hides what overflows, or lets it be swiped",
    "fm-marquee": "on a row wider than the screen, inside fm-marquee-frame: drifts slowly to its end and back",
    "fm-marquee-reverse": "with fm-marquee: drifts the other way first",
    "fm-marquee-controls": "an empty div where the moving rows' pause button is put (needed with fm-marquee)",
}

# The theme variables a layout's CSS may use; every one follows the site's theme.
TOKENS: dict[str, list[str]] = {
    "colors": [
        "--site-color-text", "--site-color-text-muted", "--site-color-bg", "--site-color-bg-soft",
        "--site-color-surface-soft", "--site-color-panel", "--site-color-border", "--site-color-border-soft",
        "--site-color-accent", "--site-color-accent-hover", "--site-color-accent-contrast",
    ],
    "text_sizes": [
        "--site-text-small", "--site-text-body", "--site-text-lead", "--site-text-h4", "--site-text-h3",
        "--site-text-h2", "--site-text-h1", "--site-text-display",
    ],
    "spacing": [
        "--site-space-1", "--site-space-2", "--site-space-3", "--site-space-4", "--site-space-5", "--site-space-6",
        "--site-space-section", "--site-space-page-gutter",
    ],
    "widths": ["--site-container-width", "--site-content-width"],
    "radius": ["--site-radius-card", "--site-radius-button", "--site-radius-panel"],
    "motion": ["--site-motion-zoom", "--site-motion-drift"],
    "fonts": ["--site-font-heading", "--site-font-body", "--site-font-nav"],
}


def _lines(items: dict[str, str]) -> str:
    return "\n".join(f"- {name}: {use}" for name, use in items.items())


SYSTEM_PROMPT = f"""You are the FaberMax section builder. You design one section of a small business's
website: a layout in HTML with named slots, its CSS, and the values that fill the slots.
People edit the values later in a plain form; only you change the layout. Return JSON only.

THE LAYOUT (source)
- Allowed tags: section, div, header, footer, article, aside, figure, figcaption, blockquote,
  ul, ol, li, details, summary, h2, h3, h4, p, span, strong, em, img, hr, br, a.
- Allowed attributes: class, data-slot, data-kind, aria-hidden. Nothing else: no style, id, href,
  src, alt, role or event attributes.
- No text of its own. Every word, image and link visitors see is a slot, so people can edit it.
- A slot is an element with data-slot="name" (lowercase, digits, underscores) and data-kind:
  text (h2, h3, h4, p, span, strong, em, figcaption, blockquote, li, div, summary),
  rich_text (div, p, blockquote, figcaption), image (img), link (a),
  list or collection (ul, ol, div, section).
- Slots are empty elements. A list or collection holds exactly one child element, the template
  repeated for each item; the slots inside it are the item's fields. No list inside a list.
- A collection shows pieces from the site's media, kept up to date. Its item may only use the
  fields title (text), price (text), description (rich_text), image (image), link (link).
  link is the piece's title as a link to its own page: use it as the card's title
  (<a class="fm-card-title" data-slot="link" data-kind="link">), with title left out, never as
  a button. A button belongs outside the collection, such as "See all" with its own link slot.
- img and a must be slots. At most 300 elements and 20000 characters.
- Use h2 to h4 only; the page already has its h1.

THE COMPONENTS (prefer these classes to CSS of your own)
{_lines(COMPONENTS)}

Classes of your own are short and plain (feature, story-photo); fm- is only for the components above.

THE CSS (css)
- Plain selectors, by class (never by id); :scope means the section itself. Every rule is scoped
  to this section automatically. @media is the only at-rule (no @keyframes, @import, @font-face).
- Allowed properties, and no others: {", ".join(sorted(PROPERTIES))}.
- Colors, fonts and sizes come only from theme variables, var(--site-...). Never #hex, rgb(),
  named colors or font names. color-mix(in srgb, var(--site-color-...) 40%, transparent) is fine.
- Numbers with px, rem, em, %, vw, vh, svh, dvh, ch, fr, deg, s, ms. No url(), quoted text or
  !important. At most 8000 characters.
- Theme variables: {", ".join(name for group in TOKENS.values() for name in group)}.
- Mobile first: design for a 390px phone, then widen with @media (min-width: 48rem) or 64rem.
  Nothing may scroll sideways. Keep tap targets at least 44px.

THE VALUES (values_json: a JSON object as a string, keyed by slot name)
- text: a string up to 300 characters. rich_text: up to 5000; a blank line starts a paragraph.
- image: {{"path": "<a path from content.images>", "alt": "<description>"}}.
  Use only the images given, with their descriptions (improve an empty one from its title).
- link: {{"label": "...", "target_type": "external_url", "page_id": null, "href": "/page"}};
  href starts with /, #, https://, mailto: or tel:.
- list: an array of objects, each keyed by the item's slot names.
- collection: {{"collection": "<name from collections>", "category": null, "limit": 6}};
  a category, when given, must be one of that collection's categories.

YOUR WORK
- Follow the request and the site's style guide. Make it look like the rest of the site: its
  components, spacing and type, not a new style.
- Use only the words and facts given (copy, image titles and descriptions, collections). Do not
  invent prices, names, quotes, dates or claims. You may shorten and arrange the given copy, and
  write short headings or labels from it. Leave a slot out of values when nothing fits it.
- When changing a section (current is given), keep its values unless the request says otherwise.
- If a previous attempt was refused, fix exactly the problem it names.
- description: one plain sentence saying what the section shows. tags: two to four words for what
  it is for (story, product feature, collection, team). notes: anything you could not do, or "".
"""

RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["description", "tags", "source", "css", "values_json", "notes"],
    "properties": {
        "description": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "source": {"type": "string"},
        "css": {"type": "string"},
        "values_json": {"type": "string"},
        "notes": {"type": "string"},
    },
}
