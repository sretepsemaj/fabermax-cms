from app.cms.slot_layouts.template import BuiltinLayout, Variant, soft_band

# The Picture first skin's Home (skins/picture-first/): the whole home on one screen,
# never scrolled. The site's name and a line on top, one painting at a time in the
# middle with its category and name, and the page links along the bottom. The
# paintings change on a clock, one every 8 seconds, the picture first and its words
# once it has settled (the motion engine, components/motion/engine.ts); every open
# screen shows the same painting at the same moment. Without motion the first painting
# stays. The look is the skin's (skins/picture-first.css): this CSS only places it.
HOME_STAGE = BuiltinLayout(
    key="slot_section.home_stage",
    label="Home stage",
    description="The whole home on one screen: the name on top, one painting at a time with its name, "
                "changing every few seconds, and the pages along the bottom.",
    source="""<section class="h-page">
  <header class="h-head">
    <h2 class="s-name" data-slot="name" data-kind="text"></h2>
    <p class="g-eyebrow" data-slot="tagline" data-kind="text"></p>
  </header>
  <div class="g-stage h-stage">
    <ol class="h-slides" data-slot="pieces" data-kind="collection">
      <li class="h-slide">
        <figure class="g-photo"><img data-slot="image" data-kind="image"></figure>
        <div class="g-words">
          <p class="g-eyebrow" data-slot="category" data-kind="text"></p>
          <h3 class="h-title" data-slot="title" data-kind="text"></h3>
        </div>
      </li>
    </ol>
    <a class="g-ask h-link" data-slot="action" data-kind="link"></a>
  </div>
  <div class="h-foot" data-slot="links" data-kind="list">
    <a class="h-foot-link" data-slot="link" data-kind="link"></a>
  </div>
</section>""",
    css=f""":scope {{ padding-block: 0; }}
{soft_band()}""",
    variants=(Variant("clock", "One painting at a time, every 8 seconds", "calm"),
              Variant("soft_band", "The same, on a soft background", "calm")),
    job="opening",
    page_kinds=("home",),
    use_when="the whole home of an artist or maker whose work speaks for itself: one painting at a time, "
             "on one screen; the only section on the page",
    avoid_when="a home that needs words, prices or several sections (hero, scroll-in collection)",
    labels={"name": "Name", "tagline": "Line under the name", "pieces": "Paintings to show",
            "action": "Link under the painting", "links": "Pages along the bottom", "links.link": "Page"},
    item_names={"links": "page"},
    tags=("home", "motion", "photos"),
    business_types=("maker_studio", "creative_service", "service_portfolio"),
    hints={
        "name": "The artist's or studio's name.",
        "tagline": "A few words: what the work is, as \"Pastel landscapes\".",
        "pieces": "The collection to show: three to six pieces work best.",
        "action": "Optional: where the painting leads, as \"See the work\".",
        "links": "Three or four pages.",
    },
    examples={"name": "Mary Silverwood", "tagline": "Pastel landscapes", "pieces": "work", "action": "See the work"},
)
