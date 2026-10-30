from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

COMMISSIONS = BuiltinLayout(
    key="slot_section.commissions",
    label="Commissions",
    description="How a piece made to order works, in a few steps, with a note on timing or price and a button to ask.",
    source="""<section class="order">
  <header class="order-head fm-reveal">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <p class="fm-lead" data-slot="intro" data-kind="text"></p>
  </header>
  <div class="order-body">
    <ol class="order-steps fm-in-turn" data-slot="steps" data-kind="list">
      <li class="order-step fm-reveal">
        <div class="order-words">
          <h3 class="fm-heading-4" data-slot="title" data-kind="text"></h3>
          <p class="fm-meta order-text" data-slot="text" data-kind="text"></p>
        </div>
      </li>
    </ol>
    <p class="fm-meta order-note" data-slot="note" data-kind="text"></p>
    <a class="fm-button order-action" data-slot="action" data-kind="link"></a>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.order {{ display: grid; gap: var(--site-space-5); {FRAME} }}
.order-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.order-body {{ display: grid; gap: var(--site-space-4); justify-items: start; }}
.order-steps {{ margin: 0; padding: 0; list-style: decimal inside; display: grid; gap: var(--site-space-3); width: 100%; }}
.order-step {{ display: list-item; padding: var(--site-space-4); border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
.order-step::marker {{ font-family: var(--site-font-heading); font-size: var(--site-text-h4); color: var(--site-color-accent); }}
.order-words {{ display: grid; gap: var(--site-space-1); margin-block-start: var(--site-space-1); }}
.order-text {{ font-size: var(--site-text-body); line-height: 1.6; }}
.order-note {{ font-style: italic; }}
@media (min-width: 48rem) {{ .order-steps {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
@media (min-width: 64rem) {{
  :scope[data-variant="beside"] .order {{ grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); gap: var(--site-space-6); align-items: start; }}
  :scope[data-variant="beside"] .order-steps {{ grid-template-columns: minmax(0, 1fr); }}
}}
:scope[data-variant="line"] .order-step {{ background-color: transparent; padding: var(--site-space-3) 0 0; border-radius: 0; border-top: 2px solid var(--site-color-accent); }}""",
    variants=(Variant("panels", "Steps on soft panels", "classic"), Variant("beside", "Title beside the steps", "modern"),
              Variant("line", "Steps under a colored line", "calm")),
    job="next_step",
    page_kinds=("content", "about", "home"),
    use_when="how to order a piece made to measure: the steps, what it costs, and a button to ask",
    avoid_when="pieces already made (showcase); general contact (contact and visit)",
    labels={"steps.title": "Step title", "steps.text": "What happens in this step", "note": "A note (time, price)"},
    item_names={"steps": "step"},
    tags=("commissions", "custom work", "how it works"),
    business_types=("maker_studio", "creative_service", "service_portfolio"),
    hints={
        "eyebrow": "A few words above the title.",
        "title": "The title: a few words.",
        "intro": "One or two sentences: what people can ask for.",
        "steps": "Three steps work best.",
        "steps.title": "The step, in a few words.",
        "steps.text": "One sentence.",
        "note": "Optional: timing or price, such as Most pieces take two weeks.",
        "action": "The button to ask.",
    },
    examples={
        "eyebrow": "Made to order",
        "title": "A piece just for you",
        "intro": "Tell me what you love, and I will make it.",
        "steps.title": "Tell me what you have in mind",
        "steps.text": "Colors, size, an occasion: anything helps.",
        "note": "Most pieces take two to three weeks.",
        "action": "Ask about a commission",
    },
)
