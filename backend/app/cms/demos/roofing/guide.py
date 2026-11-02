from .common import DemoPage, link

GUIDE = DemoPage(
    seo_title="Planning a roofing enquiry | Roofline Studio demo guide",
    seo_description="Prepare clear questions before contacting a roofing professional: your observations, previous work, proposed scope and next steps. An original sample guide.",
    sections=(
        {
            "eyebrow": "Field notes / Planning",
            "title": "Before the first call.",
            "body": "You do not need to know the name of every roof component to start a useful conversation. A short description of the concern and a few clear questions are a better starting point than trying to diagnose it yourself.\n\nThis original sample guide shows how a roofing website can help visitors prepare. It is general enquiry guidance, not an inspection, a repair specification or emergency advice.",
        },
        {
            "eyebrow": "01 / Observe",
            "title": "Describe, rather than diagnose.",
            "body": "Write down what you have noticed and where it appears. Include when it began and whether the concern changes after rain or wind. Separate things you have seen from things you suspect.\n\nUse existing photographs or images taken safely from the ground. Do not climb onto a roof, use a ladder or enter an unsafe area to gather information for an enquiry.\n\nIf there is an immediate threat to people or property, seek appropriate local help rather than waiting for a routine website enquiry.",
        },
        {
            "eyebrow": "02 / Gather",
            "title": "Bring the useful background.",
            "body": "Previous inspection reports, repair dates and warranty paperwork can help explain the property's history. If you do not have that information, say so; there is no need to guess.\n\nNote practical questions about access, occupancy and timing. Share personal information only through a contractor's verified contact channels, and ask how any documents or photographs will be used.\n\nA useful brief can be simple: what you noticed, when you noticed it, relevant previous work and the questions you want answered.",
        },
        {
            "eyebrow": "03 / Clarify",
            "title": "Ask what happens next.",
            "body": "Before arranging an assessment, ask what it covers and whether there is a fee. Find out who will attend, what access is needed and how the findings will be explained.\n\nWhen reviewing a proposal, ask for the scope, exclusions, price and payment arrangements in writing. Discuss scheduling, cleanup and any warranty terms rather than assuming they are included.\n\nCheck a real contractor's credentials through appropriate local sources. This demonstration does not recommend a contractor, verify a licence or offer roofing services.",
        },
        {
            "title": "See the conversation in context.",
            "text": "Explore how the same clear approach carries through to a service page.",
            "action": link("Explore the repair concept", "/services/roof-repair"),
            "second_action": link("About the demonstration", "/contact"),
        },
    ),
)
