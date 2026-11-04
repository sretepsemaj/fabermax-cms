from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

GALLERY_STRIP = BuiltinLayout(
    key="slot_section.gallery_strip",
    label="Photos",
    description="Photos or project studies with captions, optional titles and links: a row, grid, mosaic or editorial feature.",
    source="""<section class="photos">
  <header class="photos-head fm-reveal">
    <p class="fm-eyebrow photos-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <ul class="photos-list fm-in-turn" data-slot="photos" data-kind="list">
    <li class="photos-item fm-reveal">
      <figure class="photos-figure">
        <img class="photos-photo" data-slot="photo" data-kind="image">
        <figcaption class="photos-details">
          <p class="fm-eyebrow photos-label" data-slot="label" data-kind="text"></p>
          <h3 class="fm-card-title photos-title" data-slot="title" data-kind="text"></h3>
          <p class="fm-meta photos-caption" data-slot="caption" data-kind="text"></p>
          <a class="photos-link" data-slot="link" data-kind="link"></a>
        </figcaption>
      </figure>
    </li>
  </ul>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.photos {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.photos-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.photos-list {{ list-style: none; margin: 0; padding: 0; display: grid; grid-auto-flow: column; grid-auto-columns: min(78%, 22rem); gap: var(--site-space-3); overflow-x: auto; scroll-snap-type: x mandatory; overscroll-behavior-x: contain; padding-block-end: var(--site-space-2); }}
.photos-item {{ scroll-snap-align: start; min-width: 0; }}
.photos-figure {{ margin: 0; display: grid; gap: var(--site-space-2); }}
.photos-details {{ display: grid; gap: var(--site-space-1); align-content: start; min-width: 0; }}
.photos-details:empty {{ display: none; }}
.photos-details:not(:has(> *)) {{ display: none; }}
.photos-link {{ display: inline-flex; align-items: center; justify-self: start; min-height: 44px; color: var(--site-color-text); font-size: var(--site-text-small); text-decoration: underline; text-underline-offset: 0.3em; }}
.photos-link:focus-visible {{ outline: 2px solid var(--site-color-accent); outline-offset: 4px; }}
.photos-photo {{ display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: var(--site-picture-fit, cover); border-radius: var(--site-radius-card); }}
:scope[data-variant="grid"] .photos-list {{ grid-auto-flow: row; grid-auto-columns: auto; grid-template-columns: repeat(2, minmax(0, 1fr)); overflow-x: visible; }}
@media (min-width: 48rem) {{ :scope[data-variant="grid"] .photos-list {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
@media (min-width: 64rem) {{ :scope[data-variant="grid"] .photos-list {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
:scope[data-variant="mosaic"] .photos-list {{ grid-auto-flow: row dense; grid-auto-columns: auto; grid-template-columns: repeat(2, minmax(0, 1fr)); overflow-x: visible; }}
:scope[data-variant="mosaic"] .photos-item:first-child {{ grid-column: span 2; }}
:scope[data-variant="mosaic"] .photos-item:first-child .photos-photo {{ aspect-ratio: 3 / 2; }}
@media (min-width: 64rem) {{
  .photos-list {{ grid-auto-columns: calc((100% - 3 * var(--site-space-3)) / 3.5); }}
  :scope[data-variant="mosaic"] .photos-list {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
  :scope[data-variant="mosaic"] .photos-item:first-child {{ grid-row: span 2; }}
  :scope[data-variant="mosaic"] .photos-item:first-child .photos-photo {{ aspect-ratio: 4 / 5; }}
}}
:scope[data-variant="editorial"] .photos-head {{ max-width: none; border-top: 1px solid var(--site-color-border); padding-block-start: var(--site-space-4); gap: var(--site-space-3); }}
:scope[data-variant="editorial"] .photos-head h2 {{ max-width: 20ch; }}
:scope[data-variant="editorial"] .photos-head p {{ max-width: 42ch; }}
:scope[data-variant="editorial"] .photos-list {{ grid-auto-flow: row; grid-auto-columns: auto; grid-template-columns: minmax(0, 1fr); gap: var(--site-space-5); overflow-x: visible; scroll-snap-type: none; align-items: start; }}
:scope[data-variant="editorial"] .photos-item {{ border-top: 1px solid var(--site-color-border); padding-block-start: var(--site-space-3); }}
:scope[data-variant="editorial"] .photos-item:first-child {{ border-top: none; padding-block-start: 0; }}
:scope[data-variant="editorial"] .photos-figure {{ gap: var(--site-space-3); }}
:scope[data-variant="editorial"] .photos-photo {{ aspect-ratio: 3 / 2; object-fit: contain; border-radius: 0; background-color: var(--site-color-panel); }}
:scope[data-variant="editorial"] .photos-details {{ gap: var(--site-space-2); }}
:scope[data-variant="editorial"] .photos-label {{ color: var(--site-color-accent); }}
:scope[data-variant="editorial"] .photos-title {{ font-size: var(--site-text-lead); letter-spacing: -0.02em; }}
:scope[data-variant="editorial"] .photos-item:first-child .photos-title {{ font-size: var(--site-text-h2); max-width: 22ch; }}
:scope[data-variant="editorial"] .photos-caption {{ max-width: 65ch; }}
@media (min-width: 48rem) {{
  :scope[data-variant="editorial"] .photos-list {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  :scope[data-variant="editorial"] .photos-item:first-child {{ grid-column: 1 / -1; }}
}}
@media (min-width: 64rem) {{
  :scope[data-variant="editorial"] .photos-head {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: end; }}
  :scope[data-variant="editorial"] .photos-list {{ grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: var(--site-space-5); row-gap: var(--site-space-4); }}
  :scope[data-variant="editorial"] .photos-item {{ grid-column: span 4; }}
  :scope[data-variant="editorial"] .photos-item:first-child {{ grid-column: span 7; }}
  :scope[data-variant="editorial"] .photos-list:has(.photos-item:nth-child(3)) > .photos-item:first-child {{ grid-row: span 2; }}
  :scope[data-variant="editorial"] .photos-item:nth-child(2), :scope[data-variant="editorial"] .photos-item:nth-child(3) {{ grid-column: span 5; }}
  :scope[data-variant="editorial"] .photos-item:nth-child(2) .photos-figure, :scope[data-variant="editorial"] .photos-item:nth-child(3) .photos-figure {{ grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr); align-items: start; }}
  :scope[data-variant="editorial"] .photos-item:nth-child(2) .photos-photo, :scope[data-variant="editorial"] .photos-item:nth-child(3) .photos-photo {{ aspect-ratio: 1; }}
  :scope[data-variant="editorial"] .photos-item:only-child {{ grid-column: 1 / -1; grid-row: auto; }}
  :scope[data-variant="editorial"] .photos-item:only-child .photos-figure:has(.photos-details > *) {{ grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); align-items: center; gap: var(--site-space-5); }}
}}
:scope[data-variant="contrast"] {{ padding-block: calc(var(--site-space-6) * 1.25); background-color: var(--site-color-footer-bg); }}
:scope[data-variant="contrast"] .photos-head {{ max-width: none; }}
:scope[data-variant="contrast"] .photos-head .fm-heading-2 {{ font-size: var(--site-text-h1); font-weight: 700; line-height: 1.08; letter-spacing: -0.035em; max-width: 16ch; }}
:scope[data-variant="contrast"] .photos-head .fm-lead {{ max-width: 40ch; }}
:scope[data-variant="contrast"] .photos-head p, :scope[data-variant="contrast"] .photos-head h2, :scope[data-variant="contrast"] .photos-head h1, :scope[data-variant="contrast"] .photos-label, :scope[data-variant="contrast"] .photos-title, :scope[data-variant="contrast"] .photos-link {{ color: var(--site-color-footer-text); }}
:scope[data-variant="contrast"] .photos-list {{ grid-auto-flow: row; grid-auto-columns: auto; grid-template-columns: minmax(0, 1fr); gap: var(--site-space-5); overflow-x: visible; padding-block-end: 0; scroll-snap-type: none; }}
:scope[data-variant="contrast"] .photos-photo {{ height: auto; aspect-ratio: auto; object-fit: contain; border-radius: 0; }}
:scope[data-variant="contrast"] .photos-figure {{ gap: var(--site-space-4); }}
:scope[data-variant="contrast"] .photos-details {{ gap: var(--site-space-2); }}
:scope[data-variant="contrast"] .photos-title {{ font-size: var(--site-text-h3); font-weight: 600; }}
:scope[data-variant="contrast"] .photos-caption {{ color: color-mix(in srgb, var(--site-color-footer-text) 80%, var(--site-color-footer-bg)); max-width: 55ch; }}
@media (min-width: 64rem) {{
 :scope[data-variant="contrast"] .photos-head {{ grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); align-items: end; }}
 :scope[data-variant="contrast"] .photos-head .photos-eyebrow {{ grid-column: 1 / -1; }}
 :scope[data-variant="contrast"] .photos-list {{ grid-template-columns: minmax(0, 1.65fr) minmax(0, 1fr); align-items: start; }}
 :scope[data-variant="contrast"] .photos-item:nth-child(2) {{ margin-block-start: var(--site-space-6); }}
}}""",
    variants=(Variant("row", "A row to swipe through", "modern"), Variant("grid", "A grid", "classic"),
              Variant("mosaic", "One large, then smaller", "bold"),
              Variant("editorial", "Featured study with supporting cards", "modern"),
              Variant("contrast", "Contrasting project pair, photographs shown whole", "bold")),
    job="showcase",
    page_kinds=("home", "about", "content"),
    use_when="a few photos or project studies with captions; editorial puts the first study large beside supporting cards",
    avoid_when="pieces for sale with prices (showcase); one project needing a long story (story)",
    labels={"photos.caption": "Caption (optional)", "photos.label": "Short label (optional)",
            "photos.title": "Study title (optional)", "photos.link": "Study link (optional)"},
    item_names={"photos": "photo"},
    tags=("gallery", "photos", "projects", "portfolio"),
    hints={
        "eyebrow": "An optional short label above the gallery title.",
        "title": "The title: a few words.",
        "intro": "One sentence about these photos.",
        "photos": "Three studies suit editorial; four to twelve photos suit the other looks. The first is featured.",
        "photos.photo": "A photo; editorial shows it whole, other looks may crop it.",
        "photos.caption": "Describe what is shown; use verified facts for real projects.",
        "photos.label": "A short category or study number. Do not invent dates, locations or credentials.",
        "photos.title": "The project's or study's name, in a few words.",
        "photos.link": "A relevant page with more information, if one exists.",
    },
    examples={
        "title": "In the studio",
        "intro": "Where the work happens.",
        "photos.caption": "At the workbench",
    },
)
