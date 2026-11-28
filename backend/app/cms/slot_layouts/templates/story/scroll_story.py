from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

# A story told in a few photos, scrolled into instead of down: each photo holds the
# screen as the picture arrives before its words and leaves after them. The shared
# engine (components/motion/engine.ts) drives the fm-dive role (styles/motion/dive.css);
# without it the scenes stand one under another. This CSS gives words and photos their look.
SCROLL_STORY = BuiltinLayout(
    key="slot_section.scroll_story",
    label="Scroll-in story",
    description="A few photos, each with a line of story, that fill the screen one after another as people "
                "scroll: each photo grows towards them, then the next fades in over it.",
    source="""<section class="dive">
  <header class="dive-head fm-reveal">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-1" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <ol class="fm-dive" data-slot="scenes" data-kind="list">
    <li class="fm-dive-scene">
      <div class="fm-dive-stage dive-stage">
        <img class="fm-dive-photo dive-photo" data-slot="photo" data-kind="image">
        <div class="fm-dive-words dive-words">
          <h3 class="fm-heading-2 dive-title" data-slot="title" data-kind="text"></h3>
          <p class="fm-lead dive-text" data-slot="text" data-kind="text"></p>
          <a class="fm-button" data-slot="link" data-kind="link"></a>
        </div>
      </div>
    </li>
  </ol>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.dive {{ display: grid; gap: var(--site-space-5); }}
.dive-head {{ display: grid; gap: var(--site-space-2); max-width: 44rem; {FRAME} }}
.dive-head:not(:has(> *)) {{ display: none; }}
.fm-dive {{ {FRAME} }}
.dive-stage {{ background-color: {SOFT_TINT}; border-radius: var(--site-radius-card); }}
.dive-photo {{ object-fit: contain; }}
.dive-words {{ padding: var(--site-space-4); border-radius: var(--site-radius-card); background-color: color-mix(in srgb, var(--site-color-bg) 92%, transparent); color: var(--site-color-text); }}
.dive-title {{ margin: 0; text-wrap: balance; }}
.dive-text {{ margin: 0; }}
:scope[data-variant="fill"] .dive-photo {{ object-fit: cover; }}
@media (orientation: portrait) {{
  .dive-stage {{ background-color: var(--site-color-bg); }}
}}""",
    variants=(Variant("whole", "Each photo whole, on a soft background", "calm"),
              Variant("fill", "Each photo filling the screen", "bold")),
    job="story",
    page_kinds=("home", "about", "content"),
    use_when="telling the business in three to six strong photos, one short line each, once per page: "
             "the maker at work, the material, the place, the finished piece",
    avoid_when="many photos (photos, moving gallery); pieces for sale with prices (showcase); "
               "a long story (story: photo and words)",
    labels={"scenes": "Scenes", "scenes.title": "Words on the photo", "scenes.text": "One more line (optional)",
            "scenes.link": "Button (optional)"},
    item_names={"scenes": "scene"},
    tags=("story", "motion", "photos"),
    hints={
        "eyebrow": "Optional: a few words above the title.",
        "title": "Optional: a title before the story starts.",
        "intro": "Optional: one sentence before the story starts.",
        "scenes": "Three to six scenes; each fills the screen in turn.",
        "scenes.photo": "A large, sharp photo: the place, the hands at work, the piece.",
        "scenes.title": "A few words that go with this photo.",
        "scenes.text": "Optional: one short sentence more.",
        "scenes.link": "Optional: where this scene leads, such as the shop.",
    },
    examples={
        "title": "How a piece is made",
        "scenes.title": "It starts with the stone",
        "scenes.text": "Chosen by hand, one at a time.",
    },
)
