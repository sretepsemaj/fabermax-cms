from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant, soft_band

# Press articles, catalogs, price lists: things to open or read elsewhere.
LINK_LIST = BuiltinLayout(
    key="slot_section.link_list",
    label="List of links",
    description="A title, then a list of links, each with a line about it: press articles, documents, other sites.",
    source="""<section class="links">
  <header class="links-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <ul class="links-list" data-slot="links" data-kind="list">
    <li class="links-item">
      <a class="links-link fm-card-link" data-slot="link" data-kind="link"></a>
      <p class="fm-meta" data-slot="note" data-kind="text"></p>
    </li>
  </ul>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.links {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.links-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.links-list {{ display: grid; max-width: 48rem; margin: 0; padding: 0; list-style: none; border-top: 1px solid var(--site-color-border); }}
.links-item {{ position: relative; display: grid; gap: var(--site-space-1); padding-block: var(--site-space-3); border-bottom: 1px solid var(--site-color-border); }}
.links-link {{ display: inline-flex; align-items: center; min-height: 44px; font-family: var(--site-font-heading); font-size: var(--site-text-lead); color: var(--site-color-text); text-decoration: underline; text-underline-offset: 0.25em; }}
.links-link:focus-visible {{ outline: 2px solid var(--site-color-accent); outline-offset: 2px; }}
@media (min-width: 64rem) {{
  :scope[data-variant="title_beside"] .links {{ grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: var(--site-space-6); align-items: start; }}
}}
{soft_band()}""",
    variants=(Variant("stacked", "Title above the links", "classic"), Variant("title_beside", "Title beside the links", "modern"),
              Variant("soft_band", "Title above, on a soft background", "calm")),
    job="proof",
    page_kinds=("about", "content"),
    use_when="press articles, documents, catalogs or other sites to open: a name and a line about each",
    avoid_when="groups of work with photos (collections); a single button (call to action)",
    labels={"links.link": "Link", "links.note": "A line about it (optional)"},
    item_names={"links": "link"},
    tags=("press", "documents", "links"),
    hints={
        "title": "The title: a few words.",
        "intro": "Optional: one sentence before the links.",
        "links": "One item per article, document or site.",
        "links.link": "What to open, named as a visitor would look for it.",
        "links.note": "Optional: a few words about it, such as where or when it appeared.",
    },
    examples={
        "title": "In the press",
        "intro": "Click any article to read it.",
        "links.link": "Local Arts Magazine, spring issue",
        "links.note": "A feature on the studio.",
    },
)
