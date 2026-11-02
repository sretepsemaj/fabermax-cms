from app.cms.slot_layouts.template import BuiltinLayout, Variant, soft_band

# A banner of featured pieces drifting across the page in an endless loop: each piece
# fades in at one edge and out at the other, its name with it. The loop is the fm-loop
# motion role (styles/components.css, MotionControls.astro): the browser copies the row
# once so it never runs out, its speed follows the site's motion choice, it pauses when
# pointed at and with its pause button, and it stands still, swiped by hand, for motion
# none and for visitors who ask for less motion. Each piece links to its own page.
PIECE_BANNER = BuiltinLayout(
    key="slot_section.piece_banner",
    label="Banner of pieces",
    description="Featured pieces drifting across the page in an endless loop, fading in and out at the edges; "
                "each one opens its own page.",
    source="""<section class="banner">
  <div class="fm-marquee-frame banner-frame">
    <div class="fm-loop banner-row" data-slot="pieces" data-kind="collection">
      <article class="banner-item">
        <img class="banner-photo fm-zoom" data-slot="image" data-kind="image">
        <a class="banner-title fm-card-link" data-slot="link" data-kind="link"></a>
      </article>
    </div>
  </div>
  <div class="banner-controls fm-marquee-controls"></div>
</section>""",
    css=""":scope { padding-block: var(--site-space-section); overflow: clip; }
.banner { position: relative; display: grid; }
.banner-frame { width: 100%; mask-image: linear-gradient(90deg, transparent, var(--site-color-text) 14%, var(--site-color-text) 86%, transparent); }
.banner-row { display: flex; }
.banner-item { position: relative; flex: none; display: grid; gap: var(--site-space-2); width: clamp(12rem, 44vw, 20rem); margin-inline-end: var(--site-space-5); }
.banner-photo { display: block; width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: var(--site-radius-card); }
.banner-item:hover .banner-photo, .banner-item:focus-within .banner-photo { transform: scale(var(--site-motion-zoom)); }
.banner-title { font-family: var(--site-font-heading); font-size: var(--site-text-lead); color: var(--site-color-text); text-align: center; text-decoration: none; }
.banner-controls { display: block; position: absolute; top: var(--site-space-3); right: var(--site-space-page-gutter); z-index: 2; }
:scope[data-variant="photos_only"] .banner-title { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
:scope[data-variant="drift_right"] .banner-row { animation-direction: reverse; }
""" + soft_band(),
    variants=(Variant("names", "Pieces with their names, fading in and out", "modern"),
              Variant("photos_only", "Photos only, no words", "calm"),
              Variant("drift_right", "Drifting to the right", "modern"),
              Variant("soft_band", "On a soft background", "calm")),
    job="showcase",
    page_kinds=("home",),
    use_when="the first thing on a home page of photo-rich work: featured pieces drifting by in a loop, no words needed",
    avoid_when="pieces that need a price or a sentence each (showcase); rows drifting both ways with words between (moving gallery)",
    labels={"pieces": "Featured pieces"},
    tags=("products", "collection", "gallery", "motion", "banner"),
    business_types=("maker_studio", "product_business", "creative_service", "service_portfolio"),
    hints={"pieces": "The collection or category whose pieces drift by; six or more look best. Each opens its own page."},
    examples={"pieces": "work"},
)
