from .common import DemoPage, image, invitation, link, service_cards

HOME = DemoPage(
    seo_title="Roofline Studio | A considered roofing website concept",
    seo_description="Explore a fictional roofing website with clear services, original architectural illustrations and a practical planning guide. A private FaberMax design demo.",
    sections=(
        {
            "eyebrow": "Roofline Studio / Roofing concept",
            "title": "Good roofs. Clear thinking.",
            "intro": "Repair, renewal and the questions in between. A calmer way to explore what your roof needs next.",
            "photo": image("roofline"),
            "action": link("Explore the services", "/services"),
            "second_action": link("The approach", "/about"),
        },
        service_cards(),
        {
            "eyebrow": "The details matter",
            "title": "A clearer view, before a bigger decision.",
            "story": "The best starting point is understanding the problem. What have you noticed? When did it begin? What work has already been done?\n\nThis concept makes room for that conversation: useful explanations, a visible process and a straightforward next step. No invented reviews. No confusing promises.",
            "photo": image("detail"),
            "action": link("See the repair page", "/services/roof-repair"),
        },
        {
            "eyebrow": "A simpler first conversation",
            "title": "From uncertainty to a useful brief.",
            "intro": "Three steps to help you prepare an enquiry with a real roofing professional.",
            "steps": [
                {"title": "Describe what you see", "text": "Write down the concern and when you first noticed it. Stay on the ground; do not climb onto a roof to take photographs."},
                {"title": "Bring the background", "text": "Gather any previous reports, repair dates and photographs you already have."},
                {"title": "Ask for the next step", "text": "Discuss assessment, scope and a written proposal before agreeing to work."},
            ],
        },
        invitation(),
    ),
)
