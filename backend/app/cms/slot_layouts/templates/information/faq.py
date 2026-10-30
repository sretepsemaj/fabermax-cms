from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant, soft_band

FAQ = BuiltinLayout(
    key="slot_section.faq",
    label="Questions and answers",
    description="A title, then questions that open to show their answers when tapped.",
    source="""<section class="faq">
  <header class="faq-head fm-reveal">
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="faq-list" data-slot="questions" data-kind="list">
    <details class="faq-item">
      <summary class="faq-question">
        <span class="faq-text" data-slot="question" data-kind="text"></span>
        <span class="faq-icon" aria-hidden="true"></span>
      </summary>
      <div class="fm-prose faq-answer" data-slot="answer" data-kind="rich_text"></div>
    </details>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.faq {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.faq-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.faq-list {{ display: grid; max-width: 48rem; border-top: 1px solid var(--site-color-border); }}
.faq-item {{ border-bottom: 1px solid var(--site-color-border); }}
.faq-question {{ display: flex; align-items: center; justify-content: space-between; gap: var(--site-space-3); min-height: 44px; padding-block: var(--site-space-3); list-style: none; font-family: var(--site-font-heading); font-size: var(--site-text-lead); }}
.faq-question::-webkit-details-marker {{ display: none; }}
.faq-question:focus-visible {{ outline: 2px solid var(--site-color-accent); outline-offset: 2px; }}
.faq-icon {{ flex: none; width: 0.6rem; height: 0.6rem; border-right: 2px solid var(--site-color-text); border-bottom: 2px solid var(--site-color-text); transform: rotate(45deg); transition: transform 200ms ease; }}
.faq-item[open] .faq-icon {{ transform: rotate(-135deg); }}
.faq-answer {{ padding-block-end: var(--site-space-4); color: var(--site-color-text-muted); }}
@media (min-width: 64rem) {{
  :scope[data-variant="title_beside"] .faq {{ grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: var(--site-space-6); align-items: start; }}
}}
{soft_band()}""",
    variants=(Variant("stacked", "Title above the questions", "classic"), Variant("title_beside", "Title beside the questions", "modern"),
              Variant("soft_band", "Title above, on a soft background", "calm")),
    job="information",
    page_kinds=("about", "content", "contact"),
    use_when="questions people really ask, with short answers: ordering, shipping, care, commissions",
    avoid_when="a story or a list of steps (process)",
    labels={"questions.question": "Question", "questions.answer": "Answer"},
    item_names={"questions": "question"},
    tags=("faq", "questions"),
    hints={
        "title": "The title: a few words.",
        "intro": "Optional: one sentence before the questions.",
        "questions": "The questions people really ask; four to eight work best.",
        "questions.question": "The question, as a visitor would ask it.",
        "questions.answer": "A short, plain answer.",
    },
    examples={
        "title": "Questions",
        "questions.question": "Do you take custom orders?",
        "questions.answer": "Yes. Write with what you have in mind...",
    },
)
