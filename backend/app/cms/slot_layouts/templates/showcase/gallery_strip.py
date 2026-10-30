from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

GALLERY_STRIP = BuiltinLayout(
    key="slot_section.gallery_strip",
    label="Photos",
    description="A title and a set of photos with short captions: in a row to swipe, a grid, or one large with smaller ones.",
    source="""<section class="photos">
  <header class="photos-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <ul class="photos-list fm-in-turn" data-slot="photos" data-kind="list">
    <li class="photos-item fm-reveal">
      <figure class="photos-figure">
        <img class="photos-photo" data-slot="photo" data-kind="image">
        <figcaption class="fm-meta photos-caption" data-slot="caption" data-kind="text"></figcaption>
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
.photos-photo {{ display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: var(--site-radius-card); }}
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
}}""",
    variants=(Variant("row", "A row to swipe through", "modern"), Variant("grid", "A grid", "classic"),
              Variant("mosaic", "One large, then smaller", "bold")),
    job="showcase",
    page_kinds=("home", "about", "content"),
    use_when="a few photos with no words: the studio, the place, work in progress",
    avoid_when="pieces for sale with prices and their own pages (showcase)",
    labels={"photos.caption": "Caption (optional)"},
    item_names={"photos": "photo"},
    tags=("gallery", "photos"),
    hints={
        "title": "The title: a few words.",
        "intro": "One sentence about these photos.",
        "photos": "Four to twelve photos work best.",
        "photos.photo": "A photo; it may be cropped to fit.",
        "photos.caption": "A few words under the photo.",
    },
    examples={
        "title": "In the studio",
        "intro": "Where the work happens.",
        "photos.caption": "At the workbench",
    },
)
