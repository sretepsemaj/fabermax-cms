from app.cms.slot_layouts.template import BuiltinLayout, Variant, soft_band

# The Picture first skin's Content (skins/picture-first/): three or four short sections,
# each a scene that holds the screen while it is scrolled through, the image first and
# its words once it has settled, then the words leave and the image. Stacked on a phone
# and an upright tablet (image on top, words under it); side by side on a sideways
# screen, swapping sides every section. The motion is the engine's
# (components/motion/engine.ts), the look the skin's (skins/picture-first.css).
PICTURE_SCENES = BuiltinLayout(
    key="slot_section.picture_scenes",
    label="Picture scenes",
    description="Three or four short sections, each an image with a number, a heading and a few lines, "
                "held on the screen in turn as people scroll: the image first, then its words.",
    source="""<section class="c-scenes">
  <header class="s-title">
    <h2 class="s-heading" data-slot="title" data-kind="text"></h2>
    <p class="s-intro" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="c-list" data-slot="sections" data-kind="list">
    <section class="g-track c-track">
      <div class="g-stage">
        <figure class="g-photo"><img data-slot="image" data-kind="image"></figure>
        <div class="g-words">
          <p class="g-eyebrow" data-slot="number" data-kind="text"></p>
          <h3 class="c-heading" data-slot="heading" data-kind="text"></h3>
          <p class="c-body" data-slot="body" data-kind="text"></p>
          <a class="g-ask" data-slot="link" data-kind="link"></a>
        </div>
      </div>
    </section>
  </div>
</section>""",
    css=f""":scope {{ padding-block: 0; }}
{soft_band()}""",
    variants=(Variant("alternating", "Image and words, swapping sides", "calm"),
              Variant("soft_band", "The same, on a soft background", "calm")),
    job="story",
    page_kinds=("about", "content"),
    use_when="an about or content page told in three or four short parts, each with its own image: "
             "who, how, where, what next",
    avoid_when="long text (text); one photo with a few paragraphs (story: photo and words)",
    labels={"sections": "Sections", "sections.number": "Number or small label", "sections.heading": "Heading",
            "sections.body": "A few lines", "sections.link": "Link (optional)"},
    item_names={"sections": "section"},
    tags=("story", "motion", "photos"),
    business_types=("all",),
    hints={
        "title": "The page's title.",
        "intro": "Optional: one line before the sections.",
        "sections": "Three or four sections.",
        "sections.number": "Optional: a number or a few words, as \"01\".",
        "sections.heading": "A few words.",
        "sections.body": "About 40 words or fewer: it has to fit a phone's screen under the image.",
        "sections.image": "A large, sharp image; it is never cropped.",
        "sections.link": "Optional: where this section leads.",
    },
    examples={"title": "About", "sections.number": "01", "sections.heading": "The high desert",
              "sections.body": "She moved to New Mexico in the late 1980s and found everything she was looking for."},
)
