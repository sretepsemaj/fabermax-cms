from app.cms.slot_layouts.template import FRAME, BuiltinLayout, Variant

TEXT = BuiltinLayout(
    key="slot_section.text",
    label="Text",
    description="A title and paragraphs at a comfortable reading width.",
    source="""<section class="text">
  <header class="text-head">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
  </header>
  <div class="fm-prose text-body" data-slot="body" data-kind="rich_text"></div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-6); }}
.text {{ display: grid; gap: var(--site-space-4); {FRAME} }}
.text-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.text-body {{ max-width: 65ch; }}
:scope[data-variant="centered"] .text {{ justify-items: center; text-align: center; }}
:scope[data-variant="centered"] .text-head {{ justify-items: center; }}
@media (min-width: 64rem) {{
  :scope[data-variant="title_beside"] .text {{ grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: var(--site-space-6); align-items: start; }}
}}
:scope[data-variant="article"] .text {{ max-width: var(--site-content-width); }}
:scope[data-variant="article"] .text-head {{ max-width: none; }}
:scope[data-variant="article"] .text-head :is(h1, h2) {{ font-size: var(--site-text-h1); letter-spacing: -0.035em; line-height: 1.1; }}
:scope[data-variant="article"] .text-body {{ line-height: 1.8; }}""",
    variants=(Variant("left", "Aligned left", "classic"), Variant("centered", "Centered", "calm"),
              Variant("title_beside", "Title beside the words", "modern"),
              Variant("article", "Readable article opening", "modern")),
    job="information",
    page_kinds=("about", "content", "contact"),
    use_when="words to read with no photo: a biography, a CV, policies, longer explanations",
    avoid_when="short text that goes with a photo (story); a list of links (list of links)",
    labels={"body": "Paragraphs"},
    tags=("text", "about"),
    hints={
        "eyebrow": "A few words above the title.",
        "title": "The title: a few words.",
        "body": "As many paragraphs as you need; a blank line starts a new one.",
    },
    examples={
        "eyebrow": "About",
        "title": "How it started",
        "body": "A paragraph or two in your own words...",
    },
)
