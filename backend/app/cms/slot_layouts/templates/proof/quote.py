from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant, soft_band

QUOTE = BuiltinLayout(
    key="slot_section.quote",
    label="Quote",
    description="A sentence worth reading slowly, with who said it, large and centered or beside a photo.",
    source="""<section class="quote">
  <img class="quote-photo fm-picture" data-slot="photo" data-kind="image">
  <figure class="quote-body fm-after">
    <blockquote class="fm-quote quote-words" data-slot="quote" data-kind="text"></blockquote>
    <figcaption class="quote-by">
      <span class="quote-name" data-slot="name" data-kind="text"></span>
      <span class="fm-meta" data-slot="detail" data-kind="text"></span>
    </figcaption>
  </figure>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.quote {{ display: grid; gap: var(--site-space-5); justify-items: center; text-align: center; {FRAME} }}
.quote-photo {{ width: 6rem; height: 6rem; object-fit: cover; object-position: center 30%; border-radius: 50%; }}
.quote-body {{ margin: 0; display: grid; gap: var(--site-space-4); justify-items: center; max-width: 48rem; }}
.quote-words {{ font-family: var(--site-font-heading); text-wrap: balance; }}
.quote-by {{ display: grid; gap: var(--site-space-1); }}
.quote-name {{ font-family: var(--site-font-nav); font-weight: var(--site-font-weight-semibold); }}
@media (min-width: 64rem) {{
  :scope[data-variant="beside_photo"] .quote {{ grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); align-items: center; justify-items: start; text-align: start; gap: var(--site-space-6); }}
  :scope[data-variant="beside_photo"] .quote-body {{ justify-items: start; }}
}}
:scope[data-variant="beside_photo"] .quote-photo {{ width: 100%; height: auto; aspect-ratio: 4 / 5; border-radius: var(--site-radius-card); }}
{soft_band()}""",
    variants=(Variant("centered", "Large and centered", "calm"), Variant("beside_photo", "Beside a large photo", "classic"),
              Variant("soft_band", "Centered, on a soft background", "calm")),
    job="proof",
    page_kinds=("home", "about", "content"),
    use_when="one striking sentence, by the owner or about them, with who said it",
    avoid_when="several customers' words (testimonials); a paragraph of story (story)",
    labels={"quote": "The quotation", "name": "Who said it", "detail": "About them (optional)"},
    tags=("quote", "testimonial", "about"),
    hints={
        "photo": "Optional: the person who said it, or the work it is about.",
        "quote": "One or two sentences, without quotation marks.",
        "name": "Who said it.",
        "detail": "Optional: where they are from, or when.",
    },
    examples={
        "quote": "The best work starts with listening.",
        "name": "Sam Rivera",
        "detail": "Founder",
    },
)
