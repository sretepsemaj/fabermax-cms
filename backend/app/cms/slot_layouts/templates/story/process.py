from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

PROCESS = BuiltinLayout(
    key="slot_section.process",
    label="The material or process",
    description="How the work is made, in numbered steps, each with a photo and a few words.",
    source="""<section class="steps">
  <header class="steps-head fm-reveal">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <ol class="steps-list fm-in-turn" data-slot="steps" data-kind="list">
    <li class="steps-item fm-reveal">
      <div class="steps-inner">
        <img class="steps-photo" data-slot="photo" data-kind="image">
        <div class="steps-words">
          <h3 class="fm-heading-4" data-slot="title" data-kind="text"></h3>
          <p class="fm-meta steps-text" data-slot="text" data-kind="rich_text"></p>
        </div>
      </div>
    </li>
  </ol>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.steps {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.steps-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.steps-list {{ margin: 0; padding: 0; list-style: decimal-leading-zero inside; display: grid; gap: var(--site-space-5); }}
.steps-item {{ display: list-item; }}
.steps-inner {{ display: grid; gap: var(--site-space-3); align-content: start; margin-block-start: var(--site-space-2); }}
.steps-item::marker {{ font-family: var(--site-font-heading); font-size: var(--site-text-h3); color: var(--site-color-accent); }}
.steps-photo {{ display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: var(--site-radius-card); }}
.steps-words {{ display: grid; gap: var(--site-space-1); }}
.steps-text {{ font-size: var(--site-text-body); line-height: 1.6; }}
@media (min-width: 48rem) {{ .steps-list {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (min-width: 64rem) {{ .steps-list {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
@media (min-width: 48rem) {{
  :scope[data-variant="alternating"] .steps-list {{ grid-template-columns: minmax(0, 1fr); gap: var(--site-space-6); }}
  :scope[data-variant="alternating"] .steps-inner {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: center; gap: var(--site-space-5); }}
  :scope[data-variant="alternating"] .steps-item:nth-child(even) .steps-photo {{ order: 2; }}
}}
:scope[data-variant="numbers"] .steps-photo {{ display: none; }}
:scope[data-variant="numbers"] .steps-item {{ padding: var(--site-space-4); border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}""",
    variants=(Variant("row", "Steps side by side", "modern"), Variant("alternating", "Steps one by one, photo left and right", "classic"),
              Variant("numbers", "Numbered panels, no photos", "bold")),
    job="story",
    page_kinds=("about", "content", "home"),
    use_when="how the work is made, in three to six steps, with photos",
    avoid_when="questions and answers (faq); a single story (story)",
    labels={"steps.title": "Step title", "steps.text": "What happens in this step", "steps.photo": "Step photo"},
    item_names={"steps": "step"},
    tags=("process", "material", "about"),
    business_types=("maker_studio", "creative_service", "professional_service"),
    hints={
        "eyebrow": "A few words above the title.",
        "title": "The title: a few words.",
        "intro": "One sentence about how the work is made.",
        "steps": "Three to five steps work best.",
        "steps.photo": "A photo of this step; it may be cropped.",
        "steps.title": "The step, in a few words.",
        "steps.text": "One or two sentences.",
    },
    examples={
        "eyebrow": "How it is made",
        "title": "From idea to finished piece",
        "intro": "Every piece goes through the same careful steps.",
        "steps.title": "First sketch",
        "steps.text": "One short sentence about this step.",
    },
)
