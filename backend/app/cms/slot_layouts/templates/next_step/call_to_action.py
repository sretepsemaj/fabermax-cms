from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

CALL_TO_ACTION = BuiltinLayout(
    key="slot_section.call_to_action",
    label="Call to action",
    description="A short invitation and a button: visit, get in touch, see the collection.",
    source="""<section class="invite">
  <div class="invite-box fm-reveal">
    <div class="invite-words">
      <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
      <p class="fm-lead invite-text" data-slot="text" data-kind="text"></p>
    </div>
    <div class="invite-actions">
      <a class="fm-button invite-button" data-slot="action" data-kind="link"></a>
      <a class="invite-link" data-slot="second_action" data-kind="link"></a>
    </div>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-6); }}
.invite {{ {FRAME} }}
.invite-box {{ display: grid; gap: var(--site-space-4); justify-items: center; text-align: center; padding: var(--site-space-6) var(--site-space-4); border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
.invite-words {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.invite-actions {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: var(--site-space-3) var(--site-space-4); }}
.invite-link {{ display: inline-flex; align-items: center; min-height: 44px; color: var(--site-color-text); text-decoration: underline; text-underline-offset: 0.3em; }}
:scope[data-variant="accent"] .invite-box {{ background-color: var(--site-color-accent); }}
:scope[data-variant="accent"] h2, :scope[data-variant="accent"] .invite-text, :scope[data-variant="accent"] .invite-link {{ color: var(--site-color-accent-contrast); }}
:scope[data-variant="accent"] .invite-button {{ background-color: var(--site-color-accent-contrast); border-color: var(--site-color-accent-contrast); color: var(--site-color-accent); }}
:scope[data-variant="plain"] .invite-box {{ background-color: transparent; border-top: 1px solid var(--site-color-border); border-bottom: 1px solid var(--site-color-border); border-radius: 0; }}
@media (min-width: 64rem) {{
  :scope[data-variant="plain"] .invite-box {{ grid-template-columns: minmax(0, 1fr) auto; justify-items: start; text-align: start; padding-inline: 0; }}
  :scope[data-variant="plain"] .invite-actions {{ justify-content: end; }}
}}""",
    variants=(Variant("soft", "Centered, on a soft panel", "calm"), Variant("accent", "Centered, in the accent color", "bold"),
              Variant("plain", "Words and button in a line", "classic")),
    job="next_step",
    page_kinds=("home", "about", "content"),
    use_when="the end of a page: one clear next step, such as see the work, ask about a piece, get in touch",
    avoid_when="contact details and opening hours (contact and visit); the top of a page (hero)",
    labels={"title": "Heading", "text": "A sentence (optional)"},
    tags=("call to action", "contact", "visit"),
    hints={
        "title": "The invitation, in a few words.",
        "text": "One sentence: why now, or what happens next.",
        "action": "The button: what visitors should do.",
        "second_action": "Optional: another place to go, as a plain link.",
    },
    examples={
        "title": "Looking for something special?",
        "text": "Tell us what you have in mind and we will get back to you.",
        "action": "Get in touch",
        "second_action": "See all the work",
    },
)
