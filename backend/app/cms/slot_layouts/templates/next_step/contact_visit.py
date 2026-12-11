from app.cms.slot_layouts.template import FRAME, SOFT_TINT, BuiltinLayout, Variant

CONTACT_VISIT = BuiltinLayout(
    key="slot_section.contact_visit",
    label="Contact and visit",
    description="How to reach you and where to find you: email, phone, address and hours, with an optional photo.",
    source="""<section class="visit">
  <img class="visit-photo fm-picture" data-slot="photo" data-kind="image">
  <div class="visit-copy fm-after">
    <header class="visit-head">
      <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
      <p class="visit-text" data-slot="name" data-kind="text"></p>
      <p class="fm-lead" data-slot="intro" data-kind="text"></p>
    </header>
    <div class="visit-details">
      <div class="visit-block">
        <h3 class="fm-eyebrow" data-slot="reach_label" data-kind="text"></h3>
        <a class="visit-link" data-slot="email" data-kind="link"></a>
        <a class="visit-link" data-slot="phone" data-kind="link"></a>
      </div>
      <div class="visit-block">
        <h3 class="fm-eyebrow" data-slot="address_label" data-kind="text"></h3>
        <p class="visit-text" data-slot="address" data-kind="rich_text"></p>
      </div>
      <div class="visit-block">
        <h3 class="fm-eyebrow" data-slot="hours_label" data-kind="text"></h3>
        <p class="visit-text" data-slot="hours" data-kind="rich_text"></p>
      </div>
    </div>
    <ul data-slot="socials" data-kind="list">
      <li><a class="visit-link" data-slot="link" data-kind="link"></a></li>
    </ul>
    <a class="fm-button" data-slot="action" data-kind="link"></a>
  </div>
</section>""",
    css=f""":scope {{ padding-block: var(--site-space-section); }}
.visit {{ display: grid; gap: var(--site-space-5); align-items: center; {FRAME} }}
.visit-photo {{ width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover; object-position: center 30%; border-radius: var(--site-radius-card); }}
.visit-copy {{ display: grid; gap: var(--site-space-5); justify-items: start; }}
.visit-head {{ display: grid; gap: var(--site-space-2); max-width: 40rem; }}
.visit-details {{ display: grid; gap: var(--site-space-4); width: 100%; }}
.visit-block {{ display: grid; gap: var(--site-space-1); align-content: start; }}
.visit-link {{ display: inline-flex; align-items: center; min-height: 44px; color: var(--site-color-text); text-decoration: underline; text-underline-offset: 0.25em; overflow-wrap: anywhere; }}
.visit-text {{ margin: 0; line-height: 1.6; }}
@media (--tablet-up) {{ .visit-details {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
@media (--sideways) {{ :scope[data-variant="beside_photo"] .visit {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: var(--site-space-6); }} }}
@media (--sideways) {{ :scope[data-variant="beside_photo"] .visit-details {{ grid-template-columns: minmax(0, 1fr); }} }}
:scope[data-variant="panel"] .visit-photo {{ display: none; }}
:scope[data-variant="panel"] .visit-copy {{ padding: var(--site-space-5); border-radius: var(--site-radius-card); background-color: {SOFT_TINT}; }}
:scope[data-variant="in_a_row"] .visit-photo {{ aspect-ratio: 21 / 9; }}""",
    variants=(Variant("beside_photo", "Beside a photo", "classic"), Variant("in_a_row", "Details in a row, photo above", "modern"),
              Variant("panel", "Details on a soft panel, no photo", "calm")),
    job="next_step",
    page_kinds=("contact", "home", "about"),
    use_when="how to reach and find them: email, phone, address, hours, with a photo",
    avoid_when="a single button to another page (call to action)",
    labels={"name": "Name", "socials": "Social links", "socials.link": "Social link", "reach_label": "Heading above email and phone", "email": "Email", "phone": "Phone", "address_label": "Heading above the address", "address": "Address", "hours_label": "Heading above the hours", "hours": "Opening hours", "action": "Button (directions, booking)"},
    item_names={"socials": "social link"},
    tags=("contact", "visit", "hours"),
    hints={
        "name": "Optional: your name or the studio's name.",
        "socials": "Optional: one item per social profile.",
        "socials.link": "The profile's label and safe website address, such as https://instagram.com/yourstudio.",
        "photo": "Optional: the studio, the shop or you.",
        "title": "The title: a few words.",
        "intro": "One sentence: how you like to be reached.",
        "reach_label": "A small heading over email and phone.",
        "email": "Your email; the address is mailto:you@example.com.",
        "phone": "Your phone; the address is tel:+15551234567.",
        "address_label": "A small heading over the address.",
        "address": "Your address, one line per line.",
        "hours_label": "A small heading over the hours.",
        "hours": "When you are open, one line per day or range.",
        "action": "Optional: a button, such as directions or a booking page.",
    },
    examples={
        "name": "Mary Silverwood",
        "socials": "Instagram, Facebook and LinkedIn",
        "socials.link": "Instagram",
        "title": "Visit the studio",
        "intro": "Write any time; visits by appointment.",
        "reach_label": "Get in touch",
        "email": "hello@example.com",
        "phone": "(555) 123-4567",
        "address_label": "Studio",
        "address": "12 Main Street, Springfield",
        "hours_label": "Hours",
        "hours": "Saturday and Sunday, 11 to 5",
        "action": "Get directions",
    },
)
