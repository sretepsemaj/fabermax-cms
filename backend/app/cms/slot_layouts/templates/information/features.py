from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant, soft_band

# Was "Cards in a row"; the key stays, so pages that use it keep it.
FEATURES = BuiltinLayout(
    key="slot_section.card_row",
    label="Features: cards in a row",
    description="A title and a short introduction, then cards side by side, each with a photo, a title and a few words.",
    source="""<section class="cards">
  <header class="cards-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="fm-grid fm-in-turn" data-slot="cards" data-kind="list">
    <article class="fm-card cards-card fm-reveal">
      <div class="cards-frame"><img class="cards-photo fm-zoom" data-slot="photo" data-kind="image"></div>
      <div class="fm-card-body">
        <h3 class="fm-card-title" data-slot="title" data-kind="text"></h3>
        <p class="fm-meta" data-slot="text" data-kind="text"></p>
        <a class="cards-link fm-card-link" data-slot="link" data-kind="link"></a>
      </div>
    </article>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.cards {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.cards-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.cards-frame {{ overflow: hidden; border-radius: var(--site-radius-card); }}
.cards-photo {{ display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover; }}
.cards-card:hover .cards-photo {{ transform: scale(var(--site-motion-zoom)); }}
.cards-link {{ display: inline-flex; align-items: center; min-height: 44px; color: var(--site-color-text); text-decoration: underline; text-underline-offset: 0.25em; }}
{soft_band()}
@media (min-width: 64rem) {{ :scope[data-variant="two_across"] .fm-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}""",
    variants=(Variant("three_across", "Three across", "classic"), Variant("two_across", "Two across, larger", "modern"),
              Variant("soft_band", "Three across, on a soft background", "calm")),
    job="information",
    page_kinds=("home", "about", "content"),
    use_when="three or six short points, each with a photo or a title: what you offer, how you work, who you are",
    avoid_when="pieces from a collection (showcase); groups of work leading to their pages (collections)",
    labels={"cards.title": "Card title", "cards.text": "Card text", "cards.link": "Card link (optional)", "cards.photo": "Card photo"},
    item_names={"cards": "card"},
    tags=("features", "people", "steps"),
    hints={
        "title": "The title: a few words.",
        "intro": "One sentence that introduces the cards.",
        "cards": "Three or six cards work best.",
        "cards.photo": "A photo for this card; it may be cropped to fit.",
        "cards.title": "The card's title: a few words.",
        "cards.text": "One or two short sentences.",
        "cards.link": "Where this card leads, if anywhere.",
    },
    examples={
        "title": "How we work",
        "intro": "Three things worth knowing.",
        "cards.title": "Made to last",
        "cards.text": "One short sentence about it.",
        "cards.link": "Read more",
    },
)
