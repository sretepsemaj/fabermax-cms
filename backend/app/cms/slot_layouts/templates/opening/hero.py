from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

HERO = BuiltinLayout(
    key="slot_section.hero",
    label="Hero: the first thing visitors see",
    description="A large title, a sentence or two and a button, with a big photo beside, behind or under the words.",
    source="""<section class="hero">
  <div class="hero-media fm-enter fm-enter-late">
    <img class="hero-photo fm-drift" data-slot="photo" data-kind="image">
    <div class="hero-shade" aria-hidden="true"></div>
  </div>
  <div class="hero-copy fm-enter">
    <p class="fm-eyebrow hero-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-display hero-title" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead hero-intro" data-slot="intro" data-kind="text"></p>
    <div class="hero-actions">
      <a class="fm-button" data-slot="action" data-kind="link"></a>
      <a class="hero-link" data-slot="second_action" data-kind="link"></a>
    </div>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-6); }}
.hero {{ display: grid; gap: var(--site-space-5); align-items: center; {FRAME} }}
.hero-media {{ position: relative; }}
.hero-photo {{ display: block; width: 100%; height: auto; aspect-ratio: 4 / 5; object-fit: cover; object-position: center 30%; border-radius: var(--site-radius-card); }}
.hero-shade {{ display: none; }}
.hero-copy {{ display: grid; gap: var(--site-space-3); justify-items: start; }}
.hero-title {{ max-width: 16ch; }}
.hero-intro {{ max-width: 36rem; }}
.hero-actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: var(--site-space-3) var(--site-space-4); margin-block-start: var(--site-space-2); }}
.hero-link {{ display: inline-flex; align-items: center; min-height: 44px; color: var(--site-color-text); text-decoration: underline; text-underline-offset: 0.3em; }}
@media (min-width: 64rem) {{
  .hero {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: var(--site-space-6); }}
  .hero-media {{ order: 2; }}
}}
:scope[data-variant="over_photo"] {{ padding-block: 0; }}
:scope[data-variant="over_photo"] .hero {{ position: relative; max-width: none; padding-inline: 0; min-height: min(88svh, 52rem); align-items: end; }}
:scope[data-variant="over_photo"] .hero-media {{ position: absolute; inset: 0; overflow: clip; }}
:scope[data-variant="over_photo"] .hero-photo {{ height: calc(100% + var(--site-motion-drift)); margin-top: calc(var(--site-motion-drift) * -0.5); aspect-ratio: auto; border-radius: 0; }}
:scope[data-variant="over_photo"] .hero-shade {{ display: block; position: absolute; inset: 0; background-color: color-mix(in srgb, var(--site-color-text) 50%, transparent); }}
:scope[data-variant="over_photo"] .hero-copy {{ position: relative; z-index: 1; width: 100%; {FRAME} padding-block: var(--site-space-6); }}
:scope[data-variant="over_photo"] .hero-eyebrow, :scope[data-variant="over_photo"] .hero-title, :scope[data-variant="over_photo"] .hero-intro, :scope[data-variant="over_photo"] .hero-link {{ color: var(--site-color-bg); }}
@media (min-width: 64rem) {{
  :scope[data-variant="over_photo"] .hero {{ grid-template-columns: minmax(0, 1fr); }}
  :scope[data-variant="centered"] .hero {{ grid-template-columns: minmax(0, 1fr); }}
}}
:scope[data-variant="centered"] .hero {{ justify-items: center; text-align: center; }}
:scope[data-variant="centered"] .hero-copy {{ justify-items: center; order: 1; }}
:scope[data-variant="centered"] .hero-media {{ order: 2; width: 100%; }}
:scope[data-variant="centered"] .hero-photo {{ aspect-ratio: 16 / 9; }}
:scope[data-variant="centered"] .hero-actions {{ justify-content: center; }}
:scope[data-variant="editorial"] .hero-copy {{ order: 1; }}
:scope[data-variant="editorial"] .hero-media {{ order: 2; }}
:scope[data-variant="editorial"] .hero-photo {{ aspect-ratio: 5 / 4; object-position: center; border-radius: 0; }}
:scope[data-variant="editorial"] .hero-title {{ max-width: 11ch; letter-spacing: -0.045em; line-height: 1.02; }}
:scope[data-variant="editorial"] .hero-intro {{ max-width: 32ch; }}
:scope[data-variant="editorial"] .hero-eyebrow {{ color: var(--site-color-accent); }}
@media (min-width: 64rem) {{
  :scope[data-variant="editorial"] .hero {{ grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr); gap: var(--site-space-5); }}
  :scope[data-variant="editorial"] .hero-photo {{ aspect-ratio: 4 / 5; }}
}}""",
    variants=(Variant("beside", "Words beside a large photo", "classic"), Variant("over_photo", "Words over a full-width photo", "bold"),
              Variant("centered", "Words centered, a wide photo below", "calm"),
              Variant("editorial", "Editorial title beside an architectural image", "modern")),
    job="opening",
    page_kinds=("home", "about", "content"),
    use_when="the top of a page: who this is and what they offer, in one line, with a photo and a way in",
    avoid_when="anywhere but the top of a page; a second hero on the same page",
    labels={"title": "Headline", "intro": "A sentence or two", "second_action": "Second link (optional)"},
    tags=("hero", "welcome"),
    hints={
        "photo": "The photo that says the most about you; it may be cropped to fit.",
        "eyebrow": "Your name or a few words above the title.",
        "title": "What you do, in a few words.",
        "intro": "One or two sentences for a first-time visitor.",
        "action": "The main thing visitors should do.",
        "second_action": "Another place to go, shown as a plain link.",
    },
    examples={
        "eyebrow": "The studio",
        "title": "Made by hand, one piece at a time",
        "intro": "One or two sentences on what you make or do, and who it is for.",
        "action": "See the work",
        "second_action": "Our story",
    },
)
