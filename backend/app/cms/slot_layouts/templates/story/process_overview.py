"""One overview photograph beside a compact sequence of steps."""
from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

PROCESS_OVERVIEW = BuiltinLayout(
    key="slot_section.process_overview", label="Process overview",
    description="A single photograph alongside a heading and a numbered process, not a photograph for every step.",
    source='''<section class="approach">
 <img class="approach-photo" data-slot="photo" data-kind="image">
 <div class="approach-copy"><p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p><h2 class="fm-heading-1" data-slot="title" data-kind="text"></h2><p class="fm-lead" data-slot="intro" data-kind="text"></p>
 <ol class="approach-steps" data-slot="steps" data-kind="list"><li class="approach-step"><p class="fm-eyebrow" data-slot="number" data-kind="text"></p><div><h3 class="fm-heading-4" data-slot="title" data-kind="text"></h3><p class="fm-meta" data-slot="text" data-kind="text"></p></div></li></ol></div>
</section>''',
    css=f''':scope {{ background-color: var(--site-color-bg); padding-block: calc(var(--site-space-6) * 1.2); }}
.approach {{ {FRAME} display: grid; gap: var(--site-space-5); align-items: center; }}
.approach-photo {{ width: 100%; height: auto; display: block; }}
.approach-copy {{ display: grid; gap: var(--site-space-3); }}
.approach-copy h2 {{ font-weight: 700; max-width: 17ch; letter-spacing: -0.035em; line-height: 1.1; }}
.approach-steps {{ list-style: none; margin: var(--site-space-2) 0 0; padding: 0; display: grid; }}
.approach-step {{ display: grid; grid-template-columns: 2rem minmax(0, 1fr); gap: var(--site-space-3); padding-block: var(--site-space-3); border-top: 1px solid var(--site-color-border); }}
.approach-step h3 {{ font-weight: 700; margin-block-end: var(--site-space-1); }}
.approach-step .fm-meta {{ max-width: 48ch; }}
.approach-step:not(:has(> p)) {{ grid-template-columns: minmax(0, 1fr); }}
@media (min-width: 64rem) {{
 .approach:has(> img) {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: var(--site-space-6); }}
 :scope[data-variant="photo_right"] .approach-photo {{ order: 2; }}
}}''',
    variants=(Variant("photo_left", "Photo beside the process", "modern"), Variant("photo_right", "Process first, photo to the right", "classic")),
    job="story", page_kinds=("home", "about", "content"),
    use_when="one photograph explains the whole approach, with a short list of steps alongside it",
    avoid_when="each step needs its own photograph (process); a general service list without sequence (service overview)",
    tags=("process", "approach", "services"), item_names={"steps": "step"},
    hints={"photo": "One overview photo; shown whole.", "eyebrow": "A short section label.", "title": "The idea behind the process.",
           "intro": "A brief explanation.", "steps": "Three to five steps, in order.", "steps.number": "A short step number or label.",
           "steps.title": "The name of the step.", "steps.text": "What happens in this step, without unsupported promises."},
    examples={"eyebrow": "Our approach", "title": "Know what comes next.", "intro": "Explain the process before asking someone to commit.",
              "steps.number": "Step", "steps.title": "Name the step", "steps.text": "Describe what happens and what the customer needs to know."},
)
