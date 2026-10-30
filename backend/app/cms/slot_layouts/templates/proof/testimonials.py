from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

TESTIMONIALS = BuiltinLayout(
    key="slot_section.testimonials",
    label="Testimonials",
    description="What customers say: a title, then their words with their names, as cards or one after another.",
    source="""<section class="praise">
  <header class="praise-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="praise-list fm-in-turn" data-slot="testimonials" data-kind="list">
    <figure class="praise-item fm-reveal">
      <blockquote class="fm-text-lead praise-words" data-slot="quote" data-kind="text"></blockquote>
      <figcaption class="praise-by">
        <span class="praise-name" data-slot="name" data-kind="text"></span>
        <span class="fm-meta" data-slot="detail" data-kind="text"></span>
      </figcaption>
    </figure>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.praise {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.praise-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.praise-list {{ display: grid; gap: var(--site-space-4); }}
.praise-item {{ margin: 0; display: grid; gap: var(--site-space-3); align-content: space-between; padding: var(--site-space-4); border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
.praise-words {{ margin: 0; line-height: 1.55; }}
.praise-by {{ display: grid; gap: var(--site-space-1); }}
.praise-name {{ font-family: var(--site-font-nav); font-weight: var(--site-font-weight-semibold); }}
@media (min-width: 48rem) {{ .praise-list {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (min-width: 64rem) {{ .praise-list {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
:scope[data-variant="large"] .praise-list {{ grid-template-columns: minmax(0, 1fr); gap: 0; max-width: 48rem; }}
:scope[data-variant="large"] .praise-item {{ background-color: transparent; padding: var(--site-space-5) 0; border-radius: 0; border-top: 1px solid var(--site-color-border); }}
:scope[data-variant="large"] .praise-words {{ font-family: var(--site-font-heading); font-size: var(--site-text-h3); line-height: 1.4; }}
:scope[data-variant="plain"] .praise-item {{ background-color: transparent; padding: 0 0 0 var(--site-space-3); border-radius: 0; border-left: 2px solid var(--site-color-accent); }}""",
    variants=(Variant("cards", "Cards side by side", "classic"), Variant("large", "One after another, large", "bold"),
              Variant("plain", "Side by side, with a line", "calm")),
    job="proof",
    page_kinds=("home", "about", "content"),
    use_when="what two or more customers said, in their words, with their names",
    avoid_when="one quotation (quote); press articles (list of links)",
    labels={"testimonials.quote": "What they said", "testimonials.name": "Their name", "testimonials.detail": "Where they are from (optional)"},
    item_names={"testimonials": "testimonial"},
    tags=("testimonials", "reviews"),
    hints={
        "title": "The title: a few words.",
        "intro": "Optional: one sentence before the quotes.",
        "testimonials": "Two to six work best.",
        "testimonials.quote": "What they said, without quotation marks.",
        "testimonials.name": "Their name.",
        "testimonials.detail": "Optional: where they are from, or what they bought.",
    },
    examples={
        "title": "What people say",
        "testimonials.quote": "Beautifully made, and it arrived just in time.",
        "testimonials.name": "Maria",
        "testimonials.detail": "A customer",
    },
)
