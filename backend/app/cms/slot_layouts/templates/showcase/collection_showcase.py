from app.cms.slot_layouts.template import (
    FRAME,
    SOFT_TINT,
    BuiltinLayout,
    Variant,
    soft_band,
)

COLLECTION_SHOWCASE = BuiltinLayout(
    key="slot_section.collection_showcase",
    label="Showcase from a collection",
    description="A title, then pieces from one of your collections with their prices, kept up to date, and a link to see them all.",
    source="""<section class="showcase">
  <header class="showcase-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="fm-grid fm-in-turn" data-slot="pieces" data-kind="collection">
    <article class="fm-card showcase-card fm-reveal">
      <div class="showcase-frame"><img class="showcase-photo fm-zoom" data-slot="image" data-kind="image"></div>
      <div class="fm-card-body">
        <a class="fm-card-title showcase-title fm-card-link" data-slot="link" data-kind="link"></a>
        <p class="fm-price" data-slot="price" data-kind="text"></p>
      </div>
    </article>
  </div>
  <a class="fm-button showcase-all" data-slot="action" data-kind="link"></a>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.showcase {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.showcase-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.showcase-frame {{ overflow: hidden; border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
.showcase-photo {{ display: block; width: 100%; aspect-ratio: 1; object-fit: contain; }}
.showcase-card:hover .showcase-photo {{ transform: scale(var(--site-motion-zoom)); }}
.showcase-title {{ color: var(--site-color-text); text-decoration: none; }}
.showcase-title:hover {{ text-decoration: underline; text-underline-offset: 0.25em; }}
.showcase-all {{ justify-self: start; }}
{soft_band()}
@media (hover: hover) {{
  :scope[data-variant="reveal"] .showcase-card .fm-card-body {{ position: absolute; inset: 0; align-content: end; padding: var(--site-space-3); border-radius: var(--site-radius-card); box-shadow: inset 0 -7rem 4rem -3rem color-mix(in srgb, var(--site-color-text) 70%, transparent); opacity: 0; transform: translateY(0.5rem); transition: opacity 300ms ease, transform 300ms ease; }}
  :scope[data-variant="reveal"] .showcase-title, :scope[data-variant="reveal"] .showcase-card .fm-price {{ color: var(--site-color-bg); }}
  :scope[data-variant="reveal"] .showcase-card:hover .fm-card-body, :scope[data-variant="reveal"] .showcase-card:focus-within .fm-card-body {{ opacity: 1; transform: none; }}
  :scope[data-variant="reveal"] .showcase-photo {{ object-fit: var(--site-picture-fit, cover); }}
}}
@media (min-width: 64rem) {{
  :scope[data-variant="large_first"] .fm-grid > :first-child {{ grid-column: span 2; grid-row: span 2; }}
  :scope[data-variant="large_first"] .fm-grid > :first-child .fm-card-title {{ font-size: var(--site-text-h3); }}
}}""",
    variants=(Variant("grid", "A grid", "classic"), Variant("large_first", "The first piece large", "bold"),
              Variant("soft_band", "A grid, on a soft background", "calm"),
              Variant("reveal", "Photos only; name and price appear when pointed at", "modern")),
    job="showcase",
    page_kinds=("home", "content"),
    use_when="showing several pieces of one collection, with prices, kept up to date as pieces are added",
    avoid_when="one piece told large (featured piece); groups of work, one card each (collections)",
    labels={"pieces": "Pieces to show", "action": "Button to see them all"},
    tags=("products", "collection"),
    business_types=("maker_studio", "product_business", "creative_service", "service_portfolio"),
    hints={
        "title": "The title: a few words.",
        "intro": "One sentence about these pieces.",
        "pieces": "The collection to show; new pieces appear by themselves.",
        "action": "A link to the whole collection.",
    },
    examples={
        "title": "New work",
        "intro": "The latest pieces, added as they are made.",
        "pieces": "work",
        "action": "See all the work",
    },
)
