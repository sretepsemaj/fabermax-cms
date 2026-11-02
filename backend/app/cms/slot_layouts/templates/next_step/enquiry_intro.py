"""An invitation with an expandable brief, deliberately not a live form."""
from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

ENQUIRY_INTRO = BuiltinLayout(
    key="slot_section.enquiry_intro", label="Enquiry introduction",
    description="A closing invitation alongside one expandable explanation of what an enquiry involves. No form or message delivery.",
    source='''<section class="enquiry-intro">
 <div><p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p><h2 class="fm-heading-1" data-slot="title" data-kind="text"></h2><p class="fm-lead" data-slot="intro" data-kind="text"></p></div>
 <div class="enquiry-brief"><p class="fm-eyebrow" data-slot="label" data-kind="text"></p><details><summary><span data-slot="question" data-kind="text"></span></summary><div class="fm-prose" data-slot="answer" data-kind="rich_text"></div></details><p class="fm-meta" data-slot="note" data-kind="text"></p></div>
</section>''',
    css=f''':scope {{ background-color: var(--site-color-header-bg); padding-block: var(--site-space-6); }}
.enquiry-intro {{ {FRAME} display: grid; gap: var(--site-space-5); }}
.enquiry-intro h2 {{ color: var(--site-color-header-text); max-width: 14ch; font-weight: 700; line-height: 1.05; letter-spacing: -0.035em; margin-block: var(--site-space-2) var(--site-space-3); }}
.enquiry-intro .fm-eyebrow {{ color: var(--site-color-header-text); }}
.enquiry-intro .fm-lead {{ color: var(--site-color-header-text); max-width: 42ch; }}
.enquiry-brief {{ display: grid; gap: var(--site-space-3); align-content: center; border-top: 1px solid color-mix(in srgb, var(--site-color-header-text) 40%, transparent); padding-block-start: var(--site-space-4); }}
.enquiry-brief summary {{ min-height: 48px; padding: var(--site-space-3); color: var(--site-color-button-text); background-color: var(--site-color-button-bg); font-weight: 700; }}
.enquiry-brief summary:focus-visible {{ outline: 2px solid var(--site-color-header-text); outline-offset: 4px; }}
.enquiry-brief .fm-prose {{ color: var(--site-color-header-text); padding-block-start: var(--site-space-3); }}
.enquiry-brief .fm-meta {{ color: var(--site-color-header-text); }}
:scope[data-variant="plain"] {{ background-color: var(--site-color-bg); }}
:scope[data-variant="plain"] .enquiry-intro h2, :scope[data-variant="plain"] .enquiry-intro p, :scope[data-variant="plain"] .enquiry-brief .fm-prose {{ color: var(--site-color-text); }}
:scope[data-variant="plain"] .enquiry-brief {{ border-color: var(--site-color-border); }}
@media (min-width: 64rem) {{ .enquiry-intro {{ grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); gap: var(--site-space-6); }} }}''',
    variants=(Variant("band", "Invitation on the header colour", "bold"), Variant("plain", "Invitation on the page background", "calm")),
    job="next_step", page_kinds=("home", "contact", "content"),
    use_when="a closing invitation needs a short explanation of what happens next, without embedding a live form",
    avoid_when="a working enquiry form is required (contact form); several questions need answers (FAQ)",
    tags=("enquiry", "contact", "next step"),
    hints={"eyebrow": "A short section label.", "title": "The invitation.", "intro": "Why the visitor might take this next step.",
           "label": "A short label above the explanation.", "question": "What the disclosure explains.",
           "answer": "Accurate next-step information; this section never sends messages.", "note": "A caveat or practical detail, if needed."},
    examples={"eyebrow": "Your next step", "title": "Start a conversation.", "intro": "Explain the next step for someone considering your services.",
              "label": "Enquiry information", "question": "What information would help?", "answer": "Describe the information your business needs. This section does not submit an enquiry."},
)
