from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant, soft_band

# Was "Feature: photo and story"; the key stays, so pages that use it keep it.
STORY = BuiltinLayout(
    key="slot_section.feature_split",
    label="Story: photo and words",
    description="A photo beside a small label, a title, a few paragraphs and a button.",
    source="""<section class="feature">
  <img class="feature-photo fm-picture" data-slot="photo" data-kind="image">
  <div class="feature-copy fm-after">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-1" data-slot="title" data-kind="text"></h2>
    <div class="fm-prose" data-slot="story" data-kind="rich_text"></div>
    <a class="fm-button" data-slot="action" data-kind="link"></a>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.feature {{ display: grid; gap: var(--site-space-5); align-items: center; {FRAME} }}
.feature-photo {{ width: 100%; height: auto; border-radius: var(--site-radius-card); }}
.feature-copy {{ display: grid; gap: var(--site-space-3); justify-items: start; }}
@media (min-width: 64rem) {{ .feature {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: var(--site-space-6); }} }}
{soft_band()}
@media (min-width: 64rem) {{ :scope[data-variant="photo_right"] .feature-photo {{ order: 2; }} }}""",
    variants=(Variant("photo_left", "Photo on the left", "classic"), Variant("photo_right", "Photo on the right", "classic"),
              Variant("soft_band", "Photo on the left, on a soft background", "calm")),
    job="story",
    page_kinds=("home", "about", "content"),
    use_when="a few paragraphs that go with one photo: the maker, the material, why the work is made",
    avoid_when="long text with no photo (text); one piece for sale (featured piece)",
    tags=("story", "product feature"),
    hints={
        "photo": "A photo of the piece, the place or the person; shown whole.",
        "eyebrow": "A few words above the title.",
        "title": "The title: a few words.",
        "story": "Two or three short paragraphs.",
        "action": "Where visitors go next.",
    },
    examples={
        "eyebrow": "New this season",
        "title": "The story behind the work",
        "story": "A few sentences on how the work began and what makes it yours...",
        "action": "See the collection",
    },
)
