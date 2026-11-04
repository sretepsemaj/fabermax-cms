from app.cms.slot_layouts.template import SOFT_TINT, BuiltinLayout, Variant, soft_band

# Two rows of a collection's pieces drifting slowly in opposite directions, the words in
# the band between them. The drift is the fm-marquee motion role (styles/components.css):
# its speed follows the site's motion choice, it pauses when pointed at and with its pause
# button, and it stands still, the rows swiped by hand, for motion none and for visitors
# who ask for less motion. A piece's name and price appear on its photo when pointed at;
# on a phone, with nothing to point with, they show under it.
MOVING_GALLERY = BuiltinLayout(
    key="slot_section.moving_gallery",
    label="Moving gallery",
    description="Your work in one or two rows of photos drifting slowly across the page, with your words between them; "
                "a piece's name and price appear when it is pointed at.",
    source="""<section class="moving">
  <div class="fm-marquee-frame moving-frame">
    <div class="moving-controls fm-marquee-controls"></div>
    <div class="fm-marquee moving-row" data-slot="pieces" data-kind="collection">
      <article class="moving-item">
        <img class="moving-photo fm-zoom" data-slot="image" data-kind="image">
        <div class="moving-caption">
          <a class="moving-title fm-card-link" data-slot="link" data-kind="link"></a>
          <p class="moving-price" data-slot="price" data-kind="text"></p>
        </div>
      </article>
    </div>
  </div>
  <header class="moving-words fm-reveal">
    <h2 class="fm-heading-1 moving-heading" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead moving-intro" data-slot="intro" data-kind="text"></p>
    <div class="moving-actions">
      <a class="fm-button" data-slot="action" data-kind="link"></a>
    </div>
  </header>
  <div class="fm-marquee-frame moving-frame moving-second">
    <div class="fm-marquee fm-marquee-reverse moving-row" data-slot="more_pieces" data-kind="collection">
      <article class="moving-item">
        <img class="moving-photo fm-zoom" data-slot="image" data-kind="image">
        <div class="moving-caption">
          <a class="moving-title fm-card-link" data-slot="link" data-kind="link"></a>
          <p class="moving-price" data-slot="price" data-kind="text"></p>
        </div>
      </article>
    </div>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); overflow: clip; }}
.moving {{ display: grid; gap: var(--site-space-5); }}
.moving-row {{ display: flex; gap: var(--site-space-4); padding-inline: var(--site-space-page-gutter); }}
.moving-item {{ position: relative; flex: none; width: clamp(11rem, 42vw, 19rem); overflow: hidden; border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
.moving-photo {{ display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: var(--site-picture-fit, cover); }}
.moving-item:hover .moving-photo, .moving-item:focus-within .moving-photo {{ transform: scale(var(--site-motion-zoom)); }}
.moving-caption {{ display: grid; gap: var(--site-space-1); padding: var(--site-space-3); }}
.moving-title {{ font-family: var(--site-font-heading); font-size: var(--site-text-lead); color: var(--site-color-text); text-decoration: none; }}
.moving-price {{ margin: 0; color: var(--site-color-text-muted); font-size: var(--site-text-small); }}
.moving-words {{ display: grid; gap: var(--site-space-3); justify-items: center; text-align: center; max-width: 44rem; margin-inline: auto; padding-inline: var(--site-space-page-gutter); }}
.moving-heading {{ text-wrap: balance; }}
.moving-actions {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: var(--site-space-3); }}
@media (hover: hover) {{
  .moving-caption {{ position: absolute; inset: auto 0 0 0; background-color: color-mix(in srgb, var(--site-color-bg) 88%, transparent); opacity: 0; transform: translateY(0.5rem); transition: opacity 300ms ease, transform 300ms ease; }}
  .moving-item:hover .moving-caption, .moving-item:focus-within .moving-caption {{ opacity: 1; transform: none; }}
}}
:scope[data-variant="one_row"] .moving-second {{ display: none; }}
:scope[data-variant="words_first"] .moving-words {{ order: -1; }}
{soft_band()}
.moving-frame {{ position: relative; width: 100%; }}
.moving-controls {{ display: block; position: absolute; top: var(--site-space-3); right: var(--site-space-page-gutter); z-index: 2; }}""",
    variants=(Variant("two_rows", "Two rows drifting apart, words between", "bold"),
              Variant("one_row", "One row, words under it", "modern"),
              Variant("words_first", "Words first, then the rows", "modern"),
              Variant("soft_band", "Two rows, on a soft background", "calm")),
    job="showcase",
    page_kinds=("home", "content"),
    use_when="near the top of a page of photo-rich work: pieces of a collection drifting slowly by, once per page",
    avoid_when="a still grid of pieces with prices (showcase); a few photos without pages of their own (photos)",
    labels={"pieces": "Pieces in the first row", "more_pieces": "Pieces in the second row (optional)",
            "title": "Heading", "action": "Button (see the work)"},
    tags=("products", "collection", "gallery", "motion"),
    business_types=("maker_studio", "product_business", "creative_service", "service_portfolio"),
    hints={
        "title": "A few words that sum up the work.",
        "intro": "Optional: a sentence under the heading.",
        "pieces": "The collection whose pieces drift in the first row; new pieces appear by themselves.",
        "more_pieces": "Optional: a second row, drifting the other way: another collection or category.",
        "action": "A link to the whole collection.",
    },
    examples={
        "title": "Made by hand, one piece at a time",
        "intro": "Point at a piece to see its name and price.",
        "pieces": "work",
        "more_pieces": "work",
        "action": "See all the work",
    },
)
