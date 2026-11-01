"""Supporting pages keep every navigation link useful without invented proof."""
from .common import DemoPage, image, invitation, service_cards

SERVICES = DemoPage(
    seo_title="Repair, renewal and planning | Roofline Studio demo",
    seo_description="Browse a fictional roofing service collection: repair, renewal and planning. Original example content demonstrating a clearer construction website structure.",
    sections=(
        {"eyebrow": "Service concepts", "title": "Find your starting point.",
         "body": "Not every visitor arrives with the same question. Some have noticed a concern; others are planning ahead. A clear service structure gives each person a useful place to begin.\n\nThese are example service categories for a fictional business, not offers from a real contractor."},
        service_cards(), invitation(),
    ),
)

PROJECTS = DemoPage(
    seo_title="Architectural concept gallery | Roofline Studio demo",
    seo_description="View original architectural illustrations created for the Roofline Studio roofing demo. These are design concepts, not customer projects or repair photographs.",
    sections=(
        {"eyebrow": "Concept gallery", "title": "Space for work worth showing.",
         "body": "A real project gallery should show the contractor's own work, with permission and accurate descriptions. For this private example, we have created architectural illustrations instead.\n\nNo image here depicts a completed roofing job, a customer's home or a before-and-after result."},
        {"title": "Three original studies.", "intro": "Form, material and detail—drawn for this demonstration.", "photos": [
            {"photo": image("roofline"), "caption": "Study 01 / A quiet roofline. Original illustration; not a completed project."},
            {"photo": image("detail"), "caption": "Study 02 / Light and clay. Original illustration; not a completed project."},
            {"photo": image("materials"), "caption": "Study 03 / Layered forms. Original illustration; not a construction specification."},
        ]},
        invitation(),
    ),
)

ABOUT = DemoPage(
    seo_title="A website designed around clarity | Roofline Studio demo",
    seo_description="Meet the idea behind Roofline Studio: a fictional roofing brand demonstrating coordinated design, useful content and clear next steps. Built with FaberMax.",
    sections=(
        {"eyebrow": "About the concept", "title": "Built around clarity.", "photo": image("roofline"),
         "story": "Roofline Studio is a fictional business created to test a better kind of construction website. The design brings the header, footer and page sections together as one coordinated family.\n\nThe content is original. The architectural illustrations are original. There are no borrowed customer photographs, invented testimonials or claims about a real contractor's experience."},
        {"eyebrow": "What the design makes room for", "title": "Useful before it is persuasive.",
         "intro": "Three principles behind this example.", "steps": [
             {"title": "Clear choices", "text": "Services and next steps are easy to find, with straightforward language rather than repeated keywords."},
             {"title": "Evidence, not decoration", "text": "A real business would add its verified credentials and approved project photographs. This demo does not invent them."},
             {"title": "A consistent experience", "text": "The same visual language carries from the opening page to the practical guide and contact information."},
         ]},
        invitation(),
    ),
)

CONTACT = DemoPage(
    seo_title="About enquiries in this demonstration | Roofline Studio",
    seo_description="Roofline Studio is a fictional design demonstration. No enquiries, bookings or personal details are collected, and no roofing services are provided here.",
    sections=(
        {"eyebrow": "Demonstration / No live enquiries", "title": "A preview, not a contractor.",
         "body": "This is where a real business would provide its verified contact details and enquiry options. Roofline Studio is fictional, so we do not display a made-up phone number, address or booking form.\n\nNo message can be sent from this demonstration. Please do not submit personal information. If you need roofing help, contact a real professional through their verified channels."},
        {"title": "What is—and is not—working here.", "questions": [
            {"question": "Can I book a roof inspection?", "answer": "No. Roofline Studio is a fictional design example, not a service provider."},
            {"question": "Does this page collect my information?", "answer": "There is no enquiry form, analytics integration or booking service in this local demonstration."},
            {"question": "Are the images real projects?", "answer": "No. They are original architectural illustrations, clearly labelled as concepts."},
            {"question": "What would a real launch require?", "answer": "Approved business content, verified contact details, privacy information and a tested enquiry workflow, including delivery, spam protection and error handling."},
        ]},
    ),
)
