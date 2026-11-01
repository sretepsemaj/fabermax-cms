from .common import GUIDE_PATH, DemoPage, image, invitation, link

REPAIR = DemoPage(
    seo_title="Roof repair, explained clearly | Roofline Studio demo",
    seo_description="A sample roof-repair page showing how to explain concerns, assessment and next steps clearly. Fictional business; no live roofing services or bookings.",
    sections=(
        {
            "eyebrow": "Service concept / Roof repair",
            "title": "First, understand the problem.",
            "intro": "A stain, a drip or a change after a storm can leave you with questions. A useful repair enquiry starts with what you have noticed—not a diagnosis made from a distance.",
            "photo": image("detail"),
            "action": link("Prepare your enquiry", GUIDE_PATH),
            "second_action": link("All service concepts", "/services"),
        },
        {
            "eyebrow": "Make the conversation useful",
            "title": "Tell the story of the concern.",
            "story": "Note where the concern appears, when it started and whether it changes with the weather. Existing photographs or paperwork can provide useful background.\n\nKeep observations separate from assumptions. A qualified professional can explain what an assessment involves and what information is needed to recommend a next step. This page is an example of clear communication, not a remote inspection.",
            "photo": image("materials"),
            "action": link("Read the preparation guide", GUIDE_PATH),
        },
        {
            "eyebrow": "A process worth explaining",
            "title": "What a clear proposal should help you understand.",
            "intro": "Use these questions when speaking with a real contractor. This fictional business does not carry out assessments or repairs.",
            "steps": [
                {"title": "The assessment", "text": "What will be checked, what access is needed and are there any assessment fees?"},
                {"title": "The recommended scope", "text": "What work is proposed, why is it recommended and which items are outside the price?"},
                {"title": "The arrangements", "text": "What are the expected schedule, payment terms, cleanup arrangements and written warranty terms, if any?"},
            ],
        },
        {
            "title": "Questions before the first call.",
            "intro": "Practical preparation, without guessing what is happening on your roof.",
            "questions": [
                {"question": "Should I climb up to get photographs?", "answer": "No. Use photographs you already have or can take safely from the ground. Leave roof access and inspection to suitably qualified professionals."},
                {"question": "Can this website tell me whether I need a repair?", "answer": "No. This is a fictional design demonstration. It cannot inspect your property, diagnose a concern or recommend a repair."},
                {"question": "What should I have ready for a contractor?", "answer": "A short description of the concern, when you noticed it, and any previous repair records. Ask the contractor what other information would help."},
                {"question": "Can I request a quote here?", "answer": "Not in this demonstration. There is no live contractor, booking system or enquiry delivery behind this site."},
            ],
        },
        invitation(),
    ),
)
