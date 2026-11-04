from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

FEATURED_PIECE = BuiltinLayout(
    key="slot_section.featured_piece",
    label="Featured piece",
    description="One piece shown large, with its name, price, details and story, and a button.",
    source="""<section class="piece">
  <figure class="piece-figure fm-picture">
    <img class="piece-photo" data-slot="photo" data-kind="image">
  </figure>
  <div class="piece-copy fm-after">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-1" data-slot="name" data-kind="text"></h2>
    <p class="fm-price piece-price" data-slot="price" data-kind="text"></p>
    <p class="fm-meta" data-slot="details" data-kind="text"></p>
    <div class="fm-prose" data-slot="story" data-kind="rich_text"></div>
    <a class="fm-button" data-slot="action" data-kind="link"></a>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.piece {{ display: grid; gap: var(--site-space-5); align-items: center; {FRAME} }}
.piece-figure {{ margin: 0; display: flex; align-items: center; justify-content: center; padding: var(--site-space-4); border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
.piece-photo {{ display: block; max-width: 100%; max-height: 36rem; width: auto; height: auto; object-fit: contain; }}
.piece-copy {{ display: grid; gap: var(--site-space-3); justify-items: start; }}
.piece-price {{ font-size: var(--site-text-lead); }}
@media (min-width: 64rem) {{
  .piece {{ grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: var(--site-space-6); }}
  :scope[data-variant="photo_right"] .piece {{ grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); }}
  :scope[data-variant="photo_right"] .piece-figure {{ order: 2; }}
}}
:scope[data-variant="open"] .piece-figure {{ background-color: transparent; padding: 0; }}
:scope[data-variant="open"] .piece-photo {{ border-radius: var(--site-radius-card); }}""",
    variants=(Variant("photo_left", "Photo on the left, on a soft panel", "classic"), Variant("photo_right", "Photo on the right, on a soft panel", "classic"),
              Variant("open", "Photo on the left, no panel", "modern")),
    job="showcase",
    page_kinds=("home", "content"),
    use_when="one piece told large: its photo, its story, its price and a way to ask about it",
    avoid_when="several pieces (showcase); a story without a piece (story)",
    labels={"name": "Name of the piece", "details": "Materials and size", "story": "Its story", "action": "Button (ask about it)"},
    tags=("product feature", "piece"),
    business_types=("maker_studio", "product_business"),
    hints={
        "photo": "The piece; shown whole, never cropped.",
        "eyebrow": "A few words above the name, such as New or One of a kind.",
        "name": "The piece's name.",
        "price": "The price, as you write it.",
        "details": "Materials, size or colors, in one line.",
        "story": "A paragraph or two about the piece.",
        "action": "Where to see or ask about it.",
    },
    examples={
        "eyebrow": "One of a kind",
        "name": "Name of the piece",
        "price": "$195",
        "details": "Materials · size",
        "story": "A few words on how it was made...",
        "action": "Ask about this piece",
    },
)
