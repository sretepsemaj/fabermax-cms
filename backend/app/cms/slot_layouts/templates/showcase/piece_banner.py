from app.cms.slot_layouts.template import BuiltinLayout, Variant, soft_band

# A banner of featured pieces drifting across the page in an endless loop: each piece
# fades in at one edge and out at the other, its name with it. The loop is the fm-loop
# motion role (styles/components.css, MotionControls.astro): the browser copies the row
# once so it never runs out, its speed follows the site's motion choice, it pauses when
# pointed at or focused, and it stands still, swiped by hand, for motion none and for
# visitors who ask for less motion. Each piece links to its own page. A front page of
# images only: no pause button, and its heading (the site's name, as the page's h1)
# is there for search engines and screen readers but not shown.
PIECE_BANNER = BuiltinLayout(
    key="slot_section.piece_banner",
    label="Banner of pieces",
    description="Featured pieces drifting across the page in an endless loop, fading in and out at the edges; "
                "each one opens its own page, and can show its name only when pointed at.",
    source="""<section class="banner">
  <h2 class="banner-heading" data-slot="title" data-kind="text"></h2>
  <div class="fm-marquee-frame banner-frame fm-picture">
    <div class="fm-loop banner-row" data-slot="pieces" data-kind="collection">
      <article class="banner-item">
        <img class="banner-photo fm-zoom" data-slot="image" data-kind="image">
        <a class="banner-title fm-card-link" data-slot="link" data-kind="link"></a>
      </article>
    </div>
  </div>
</section>""",
    css=""":scope { padding-block: var(--site-space-section); overflow: clip; }
.banner { position: relative; display: grid; }
.banner-frame { width: 100%; mask-image: linear-gradient(90deg, transparent, var(--site-color-text) 14%, var(--site-color-text) 86%, transparent); }
.banner-row { display: flex; }
.banner-item { position: relative; flex: none; display: grid; gap: var(--site-space-2); width: clamp(12rem, 44vw, 20rem); margin-inline-end: var(--site-space-5); }
.banner-photo { display: block; width: 100%; aspect-ratio: 1; object-fit: var(--site-picture-fit, cover); border-radius: var(--site-radius-card); }
.banner-item:hover .banner-photo, .banner-item:focus-within .banner-photo { transform: scale(var(--site-motion-zoom)); }
.banner-title { font-family: var(--site-font-heading); font-size: var(--site-text-lead); color: var(--site-color-text); text-align: center; text-decoration: none; }
.banner-heading { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
:scope[data-variant="photos_only"] .banner-title { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
:scope[data-variant="drift_right"] .banner-row, :scope[data-variant="names_on_hover_right"] .banner-row { animation-direction: reverse; }
/* Names when pointed at: on a screen with a pointer the name waits, hidden, as a label
   inside the foot of the photo and fades in when the piece is pointed at or focused (the
   row pauses then); on a phone, with nothing to point with, it stays under the photo.
   The label shares the photo's grid cell instead of being positioned, so the link still
   covers the whole piece; the photo does not zoom, so it never covers the label. */
@media (hover: hover) {
  :scope[data-variant="names_on_hover"] .banner-item, :scope[data-variant="names_on_hover_right"] .banner-item { gap: 0; }
  :scope[data-variant="names_on_hover"] .banner-photo, :scope[data-variant="names_on_hover_right"] .banner-photo,
  :scope[data-variant="names_on_hover"] .banner-title, :scope[data-variant="names_on_hover_right"] .banner-title { grid-area: 1 / 1; }
  :scope[data-variant="names_on_hover"] .banner-title, :scope[data-variant="names_on_hover_right"] .banner-title { align-self: end; margin: var(--site-space-2); padding: var(--site-space-2) var(--site-space-3); border-radius: var(--site-radius-card); background-color: color-mix(in srgb, var(--site-color-bg) 90%, transparent); box-shadow: 0 2px 12px color-mix(in srgb, var(--site-color-text) 15%, transparent); opacity: 0; transform: translateY(0.5rem); transition: opacity 300ms ease, transform 300ms ease; }
  :scope[data-variant="names_on_hover"] .banner-item:hover .banner-title, :scope[data-variant="names_on_hover"] .banner-item:focus-within .banner-title,
  :scope[data-variant="names_on_hover_right"] .banner-item:hover .banner-title, :scope[data-variant="names_on_hover_right"] .banner-item:focus-within .banner-title { opacity: 1; transform: none; }
  :scope[data-variant="names_on_hover"] .banner-item:hover .banner-photo, :scope[data-variant="names_on_hover_right"] .banner-item:hover .banner-photo { transform: none; }
}
""" + soft_band(),
    variants=(Variant("names", "Pieces with their names, fading in and out", "modern"),
              Variant("names_on_hover", "Names appear when a piece is pointed at", "calm"),
              Variant("names_on_hover_right", "Drifting to the right, names when pointed at", "calm"),
              Variant("photos_only", "Photos only, no words", "calm"),
              Variant("drift_right", "Drifting to the right", "modern"),
              Variant("soft_band", "On a soft background", "calm")),
    job="showcase",
    page_kinds=("home",),
    use_when="the first thing on a home page of photo-rich work: featured pieces drifting by in a loop, no words needed",
    avoid_when="pieces that need a price or a sentence each (showcase); rows drifting both ways with words between (moving gallery)",
    labels={"pieces": "Featured pieces", "title": "Heading for search engines (not shown)"},
    tags=("products", "collection", "gallery", "motion", "banner"),
    business_types=("maker_studio", "product_business", "creative_service", "service_portfolio"),
    hints={"pieces": "The collection or category whose pieces drift by; six or more look best. Each opens its own page.",
           "title": "Optional: the site's name or a few words; read by search engines and screen readers, never shown."},
    examples={"pieces": "work", "title": "Handmade jewelry"},
)
