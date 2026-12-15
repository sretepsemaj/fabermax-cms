"""Home's ordered, still picture doorways."""
from app.cms.slot_layouts.template import BuiltinLayout, Variant

DOORWAYS = BuiltinLayout(
    key="slot_section.doorways", label="Doorways",
    description="One to four pictures, each with its title and button to a page or https website.",
    source='''<section><ul data-slot="doors" data-kind="list"><li>
<img data-slot="photo" data-kind="image">
<h2 data-slot="title" data-kind="text"></h2>
<a data-slot="action" data-kind="link"></a>
</li></ul></section>''',
    css=''' :scope { display: block; }
:scope ul { display: grid; gap: var(--site-space-4); list-style: none; padding: 0; }
:scope li { min-width: 0; }
:scope img { width: 100%; height: 40svh; object-fit: contain; }
@media (--tablet-up) { :scope ul { grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); } }
@media (--sideways) { :scope ul { grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); } }
:scope[data-variant="framed"] li { border: 1px solid var(--site-color-border); padding: var(--site-space-3); }''',
    variants=(Variant("default", "Still doors", "modern"), Variant("framed", "Framed doors", "classic")),
    job="showcase", page_kinds=("home",),
    use_when="Home offers one to four distinct destinations, each introduced by a whole picture.",
    avoid_when="One moving picture sequence with a single destination is wanted.",
    labels={"doors": "Doors", "doors.photo": "Picture", "doors.title": "Title", "doors.action": "Button"},
    item_names={"doors": "door"},
)
