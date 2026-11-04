from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant, soft_band

COLLECTIONS = BuiltinLayout(
    key="slot_section.collections",
    label="Collections",
    description="A card for each of your collections, with a photo and its name, leading to its page.",
    source="""<section class="sets">
  <header class="sets-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="sets-list fm-in-turn" data-slot="collections" data-kind="list">
    <article class="sets-card">
      <div class="sets-frame fm-picture">
        <img class="sets-photo fm-zoom" data-slot="photo" data-kind="image">
        <div class="sets-shade" aria-hidden="true"></div>
      </div>
      <div class="sets-words fm-after">
        <a class="sets-name fm-card-link" data-slot="link" data-kind="link"></a>
        <p class="fm-meta sets-text" data-slot="text" data-kind="text"></p>
      </div>
    </article>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.sets {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.sets-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.sets-list {{ display: grid; gap: var(--site-space-4); grid-template-columns: repeat(2, minmax(0, 1fr)); }}
@media (min-width: 64rem) {{ .sets-list {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
.sets-card {{ position: relative; display: grid; gap: var(--site-space-2); align-content: start; }}
.sets-frame {{ position: relative; overflow: hidden; border-radius: var(--site-radius-card); }}
.sets-photo {{ display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: var(--site-picture-fit, cover); }}
.sets-card:hover .sets-photo {{ transform: scale(var(--site-motion-zoom)); }}
.sets-shade {{ display: none; }}
.sets-words {{ display: grid; gap: var(--site-space-1); }}
.sets-name {{ display: inline-flex; align-items: center; min-height: 44px; font-family: var(--site-font-heading); font-size: var(--site-text-h4); color: var(--site-color-text); text-decoration: none; }}
.sets-name:hover {{ text-decoration: underline; text-underline-offset: 0.25em; }}
:scope[data-variant="tiles"] .sets-card {{ gap: 0; }}
:scope[data-variant="tiles"] .sets-shade {{ display: block; position: absolute; inset: 0; background-color: color-mix(in srgb, var(--site-color-text) 35%, transparent); }}
:scope[data-variant="tiles"] .sets-words {{ position: absolute; inset: 0; align-content: end; padding: var(--site-space-3); }}
:scope[data-variant="tiles"] .sets-name, :scope[data-variant="tiles"] .sets-text {{ color: var(--site-color-bg); }}
:scope[data-variant="wide"] .sets-list {{ grid-template-columns: minmax(0, 1fr); }}
@media (min-width: 48rem) {{ :scope[data-variant="wide"] .sets-list {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
:scope[data-variant="wide"] .sets-photo {{ aspect-ratio: 3 / 2; }}
@media (hover: hover) {{
  :scope[data-variant="reveal"] .sets-card {{ gap: 0; }}
  :scope[data-variant="reveal"] .sets-words {{ position: absolute; inset: 0; align-content: end; padding: var(--site-space-3); border-radius: var(--site-radius-card); box-shadow: inset 0 -7rem 4rem -3rem color-mix(in srgb, var(--site-color-text) 70%, transparent); opacity: 0; transform: translateY(0.5rem); transition: opacity 300ms ease, transform 300ms ease; }}
  :scope[data-variant="reveal"] .sets-name, :scope[data-variant="reveal"] .sets-text {{ color: var(--site-color-bg); }}
  :scope[data-variant="reveal"] .sets-card:hover .sets-words, :scope[data-variant="reveal"] .sets-card:focus-within .sets-words {{ opacity: 1; transform: none; }}
}}
{soft_band()}""",
    variants=(Variant("cards", "Cards, name under the photo", "classic"), Variant("tiles", "Tiles, name over the photo", "bold"),
              Variant("wide", "Two wide cards a row", "modern"), Variant("soft_band", "Cards, on a soft background", "calm"),
              Variant("reveal", "Photos only; the name appears when pointed at", "modern")),
    job="showcase",
    page_kinds=("home", "content"),
    use_when="two to six groups of work, each a card with a photo leading to its page or another site",
    avoid_when="one piece (featured piece); many pieces of one collection (showcase)",
    labels={"collections.photo": "Card photo", "collections.link": "Collection name and where it leads", "collections.text": "A few words (optional)"},
    item_names={"collections": "card"},
    tags=("collections", "products"),
    business_types=("maker_studio", "product_business"),
    hints={
        "title": "The title: a few words.",
        "intro": "Optional: one sentence before the collections.",
        "collections": "One card per collection; four works best.",
        "collections.photo": "A photo that stands for the collection; it may be cropped.",
        "collections.link": "The collection's name, leading to its page.",
        "collections.text": "Optional: a few words, such as how many pieces.",
    },
    examples={
        "title": "Browse by collection",
        "collections.link": "Small works",
        "collections.text": "A few words about this collection",
    },
)
