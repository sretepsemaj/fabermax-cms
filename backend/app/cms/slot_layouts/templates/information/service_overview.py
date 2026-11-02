"""Numbered service summaries, without requiring decorative photographs."""
from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

SERVICE_OVERVIEW = BuiltinLayout(
    key="slot_section.service_overview", label="Service overview",
    description="A numbered introduction to services or capabilities, with short explanations.",
    source='''<section class="services">
  <header class="services-head"><div><p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p><h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2></div><p class="fm-lead" data-slot="intro" data-kind="text"></p></header>
  <ol class="services-list" data-slot="items" data-kind="list"><li class="service">
    <p class="fm-eyebrow service-number" data-slot="number" data-kind="text"></p>
    <h3 class="fm-heading-3" data-slot="title" data-kind="text"></h3>
    <p class="fm-text-body" data-slot="text" data-kind="text"></p>
  </li></ol>
</section>''',
    css=f''':scope {{ padding-block: var(--site-space-6); background-color: var(--site-color-bg); }}
.services {{ {FRAME} }}
.services-head {{ display: grid; gap: var(--site-space-3); margin-block-end: var(--site-space-5); }}
.services-head h2 {{ font-weight: 700; letter-spacing: -0.035em; max-width: 22ch; margin-block-start: var(--site-space-2); }}
.services-head p {{ max-width: 46ch; }}
.services-list {{ display: grid; grid-template-columns: minmax(0, 1fr); list-style: none; padding: 0; margin: 0; gap: var(--site-space-4); }}
.service {{ border-top: 3px solid var(--site-color-header-bg); padding-block-start: var(--site-space-4); display: grid; align-content: start; gap: var(--site-space-2); }}
.service h3 {{ font-weight: 700; }}
.service-number {{ color: var(--site-color-text-muted); }}
.service p {{ max-width: 38ch; }}
@media (min-width: 48rem) {{ :scope[data-variant="columns"] .services-list {{ grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--site-space-5); }} }}
@media (min-width: 64rem) {{
 .services-head {{ grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); align-items: end; }}
 :scope[data-variant="stacked"] .service {{ grid-template-columns: minmax(0, 0.5fr) minmax(0, 1fr) minmax(0, 1.5fr); align-items: start; gap: var(--site-space-4); }}
}}''',
    variants=(Variant("columns", "Three service summaries across", "modern"), Variant("stacked", "Number, title and explanation in rows", "classic")),
    job="information", page_kinds=("home", "content"),
    use_when="a concise overview of services, with a number or short category label for each",
    avoid_when="image-led features (features); detailed work examples (photos); a step-by-step process (process overview)",
    tags=("services", "overview", "capabilities"), item_names={"items": "service"},
    hints={"eyebrow": "A short section label.", "title": "What the services have in common.", "intro": "A brief introduction.",
           "items": "Usually three services; add only what the business actually offers.", "items.number": "A short number or category label.",
           "items.title": "Name of this service.", "items.text": "What it helps the visitor do."},
    examples={"eyebrow": "Services", "title": "Find the right starting point.", "intro": "Introduce the services your business provides.",
              "items.number": "Service", "items.title": "Your service", "items.text": "Describe who it is for and what it involves."},
)
