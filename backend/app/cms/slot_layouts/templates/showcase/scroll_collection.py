from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

# The Scroll-in story's motion (the fm-dive role, at its quick pace) filled from a
# collection: 6 to 8 pieces, each holding the screen in turn as people scroll, the next
# fading in over it. The photos do the talking: a piece's name and price appear only
# when it is pointed at, and lead to its own page; on a phone, with nothing to point
# with, a small name stays at the foot of the photo. The name's link covers the whole
# photo (fm-card-link), so the hidden caption never moves: a transform on it would
# shrink the link to the caption.
SCROLL_COLLECTION = BuiltinLayout(
    key="slot_section.scroll_collection",
    label="Scroll-in collection",
    description="Pieces from one of your collections, or one photo per category, filling the screen one after "
                "another as people scroll, each fading into the next; names appear when pointed at.",
    source="""<section class="flow">
  <header class="flow-head fm-reveal">
    <h2 class="fm-heading-1" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <ol class="fm-dive fm-dive-quick" data-slot="pieces" data-kind="collection">
    <li class="fm-dive-scene">
      <article class="fm-dive-stage flow-stage">
        <img class="fm-dive-photo flow-photo" data-slot="image" data-kind="image">
        <div class="flow-caption">
          <a class="flow-title fm-card-link" data-slot="link" data-kind="link"></a>
          <p class="flow-price" data-slot="price" data-kind="text"></p>
        </div>
      </article>
    </li>
  </ol>
  <a class="fm-button flow-all" data-slot="action" data-kind="link"></a>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.flow {{ display: grid; gap: var(--site-space-5); }}
.flow-head {{ display: grid; gap: var(--site-space-2); max-width: 44rem; {FRAME} }}
.flow-head:not(:has(> *)) {{ display: none; }}
.fm-dive {{ {FRAME} }}
.flow-stage {{ background-color: {SOFT_TINT}; border-radius: var(--site-radius-card); }}
.flow-photo {{ object-fit: contain; }}
.flow-caption {{ z-index: 1; justify-self: center; text-align: center; display: grid; gap: var(--site-space-1); padding: var(--site-space-2) var(--site-space-3); border-radius: var(--site-radius-card); background-color: color-mix(in srgb, var(--site-color-bg) 90%, transparent); }}
.flow-title {{ font-family: var(--site-font-heading); font-size: var(--site-text-lead); color: var(--site-color-text); text-decoration: none; }}
.flow-price {{ margin: 0; color: var(--site-color-text-muted); font-size: var(--site-text-small); }}
.flow-all {{ justify-self: center; }}
@media (hover: hover) {{
  .flow-caption {{ opacity: 0; transition: opacity 300ms ease; }}
  .flow-stage:hover .flow-caption, .flow-stage:focus-within .flow-caption {{ opacity: 1; }}
}}
@media (hover: none) {{
  .flow-price {{ display: none; }}
}}
:scope[data-variant="fill"] .flow-photo {{ object-fit: cover; }}""",
    variants=(Variant("whole", "Each piece whole, on a soft background", "calm"),
              Variant("fill", "Each piece filling the screen", "bold")),
    job="showcase",
    page_kinds=("home", "content"),
    use_when="near the top of a home page of photo-rich work: 6 to 8 pieces of one collection, "
             "shown large one after another, the photos doing the talking; once per page",
    avoid_when="pieces side by side with their prices (showcase); a story told in words (scroll-in story); "
               "many pieces drifting by (moving gallery)",
    labels={"pieces": "Pieces to show", "action": "Button (see them all, optional)"},
    tags=("products", "collection", "motion"),
    business_types=("maker_studio", "product_business", "creative_service", "service_portfolio"),
    hints={
        "title": "Optional: a few words before the pieces.",
        "intro": "Optional: one sentence before the pieces.",
        "pieces": "The collection to show: its pieces (6 to 8 work best), or one photo per category, "
                  "each leading to its category's page. New pieces and categories appear by themselves.",
        "action": "Optional: a link to the whole collection, after the last piece.",
    },
    examples={
        "pieces": "work",
        "action": "See all the work",
    },
)
