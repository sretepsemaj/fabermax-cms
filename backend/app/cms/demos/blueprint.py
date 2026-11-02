"""Neutral contents for proving Blueprint works without customer material."""
from typing import Any


def _image(key: str) -> dict[str, str]:
    return {"source": "path", "path": f"/demo-assets/{key}.png", "alt": "Original architectural illustration for this demonstration, not a customer project."}


def _link(label: str, anchor: str) -> dict[str, Any]:
    return {"label": label, "target_type": "external_url", "href": f"/#section-{anchor}", "page_id": None}


def blueprint_values(*, version: int = 1) -> list[dict[str, Any]]:
    return [
        {"eyebrow": f"Saved design family / Blueprint v{version}", "title": "Your business.\nA stronger first impression.",
         "intro": "This neutral example uses the saved Blueprint header, sections, footer and theme. A new business brings its own words, logo and photographs.",
         "photo": _image("roofline"), "action": _link("Enquiry information", "enquiry"), "second_action": _link("Explore the layout", "work"),
         "note": "Original sample content · No customer material"},
        {"eyebrow": "01 / Services", "title": "A clear place to begin.", "intro": "Explain the services this business actually offers, without inventing credentials or promises.",
         "items": [{"number": "01 / PLAN", "title": "Understand the need.", "text": "Replace this example with a short description of your first service."},
                   {"number": "02 / CREATE", "title": "Explain the options.", "text": "Introduce another service and the questions it helps answer."},
                   {"number": "03 / SUPPORT", "title": "Show the next step.", "text": "Describe how someone can learn more about this service."}]},
        {"eyebrow": "02 / Work", "title": "Give the work\nroom to speak.", "intro": "The layout is reusable. Each business supplies approved project imagery and accurate details.",
         "photos": [{"photo": _image("detail"), "label": "Example image / Not a real project", "title": "A place for the wider story.", "caption": "Original illustration, used to demonstrate the composition."},
                    {"photo": _image("materials"), "label": "Example image / Not a real project", "title": "A closer look at the detail.", "caption": "No customer assets are included in this example."}]},
        {"eyebrow": "03 / Approach", "title": "Make the process clear.", "intro": "Use this space to explain the actual steps of working with the business.", "photo": _image("roofline"),
         "steps": [{"number": "01", "title": "The first conversation.", "text": "Explain what information is useful at the beginning."},
                   {"number": "02", "title": "The proposed work.", "text": "Describe how the business explains the available options."},
                   {"number": "03", "title": "The next step.", "text": "Set out the arrangements without unsupported promises."}]},
        {"eyebrow": "04 / Next step", "title": "Start a conversation.", "intro": "A clear ending to the page, using the same visual family.", "label": "Local demonstration",
         "question": "Does this example send an enquiry?", "answer": "No. This section explains an enquiry; it is not a live form. Each real business needs an approved and tested contact workflow.",
         "note": "Saved design, separate content. No messages are sent."},
    ]
