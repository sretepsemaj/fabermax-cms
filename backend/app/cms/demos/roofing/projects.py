"""Original portfolio content, kept separate from the reusable gallery look."""
from typing import Any

from .common import GUIDE_PATH, DemoPage, image, invitation, link


def project_studies() -> dict[str, Any]:
    """Fresh values for the homepage and Projects recipe; never shared mutable data."""
    return {
        "title": "Selected studies.",
        "intro": "Form, light and material. Three original illustrations—not completed roofing projects.",
        "photos": [
            {
                "photo": image("roofline"), "label": "01 / Featured concept", "title": "A quieter silhouette.",
                "caption": "A simple roofline over a compact courtyard home. This original illustration explores proportion and contrast; it is not a customer project.",
                "link": link("Explore the repair concept", "/services/roof-repair"),
            },
            {
                "photo": image("detail"), "label": "02 / Light study", "title": "Light through the roof.",
                "caption": "Warm clay and a small rooflight give the same form a different character. An original concept, not a photograph of installed work.",
                "link": link("Plan a roofing enquiry", GUIDE_PATH),
            },
            {
                "photo": image("materials"), "label": "03 / Material study", "title": "Material, in layers.",
                "caption": "Slate and warm clay become a study of texture and depth. This is an abstract illustration, not a construction specification.",
                "link": link("About the design study", "/about"),
            },
        ],
    }


PROJECTS = DemoPage(
    seo_title="Architectural project studies | Roofline Studio demo",
    seo_description="Explore three original architectural studies in a featured-project layout. Roofline Studio is fictional; these illustrations are not completed customer projects.",
    sections=(
        {"eyebrow": "Concept portfolio", "title": "Three studies. One approach.",
         "body": "A project deserves more than a thumbnail. Give it space, explain what matters and offer a useful next step.\n\nThese original illustrations demonstrate that approach without borrowing anyone's work. They do not show real customers' homes or completed roofing jobs."},
        project_studies(),
        invitation(),
    ),
)
