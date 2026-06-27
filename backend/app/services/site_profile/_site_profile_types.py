from __future__ import annotations

from typing import TypedDict

from app.schemas.site_profile import DefaultPageDefinition


class SiteProfileTypeDefinition(TypedDict):
    key: str
    label: str
    starter_pages: list[str]
    keywords: list[str]


SITE_PROFILE_TYPE_DEFINITIONS: tuple[SiteProfileTypeDefinition, ...] = (
    {
        "key": "home_service",
        "label": "Home Service",
        "starter_pages": ["Home", "Services", "About", "Service Area", "Contact"],
        "keywords": ["plumber", "plumbing", "hvac", "heating", "cooling", "electrician", "electrical", "landscaper", "landscaping", "cleaner", "cleaning", "contractor", "roofing", "roofer", "handyman", "painter", "remodeling", "renovation"],
    },
    {
        "key": "food_service",
        "label": "Food Service",
        "starter_pages": ["Home", "Menu", "About", "Gallery", "Contact"],
        "keywords": ["restaurant", "cafe", "coffee shop", "bakery", "catering", "food truck", "bistro", "eatery", "kitchen", "chef"],
    },
    {
        "key": "legal_service",
        "label": "Legal Service",
        "starter_pages": ["Home", "Services", "About", "FAQs", "Contact"],
        "keywords": ["lawyer", "attorney", "law office", "legal", "law firm", "firm", "estate planning", "family law"],
    },
    {
        "key": "financial_service",
        "label": "Financial Service",
        "starter_pages": ["Home", "Services", "About", "Resources", "Contact"],
        "keywords": ["accountant", "bookkeeper", "bookkeeping", "tax prep", "tax preparation", "financial advisor", "insurance", "wealth", "cpa", "payroll"],
    },
    {
        "key": "real_estate_service",
        "label": "Real Estate Service",
        "starter_pages": ["Home", "Services", "About", "Listings", "Contact"],
        "keywords": ["realtor", "real estate agent", "brokerage", "property management", "real estate", "listing", "listings", "broker"],
    },
    {
        "key": "health_service",
        "label": "Health Service",
        "starter_pages": ["Home", "Services", "About", "FAQs", "Contact"],
        "keywords": ["doctor", "dentist", "clinic", "therapy office", "medical", "healthcare", "chiropractor", "orthodontist", "pediatrician", "therapist"],
    },
    {
        "key": "wellness_service",
        "label": "Wellness Service",
        "starter_pages": ["Home", "Services", "About", "Offerings", "Contact"],
        "keywords": ["massage", "holistic care", "meditation", "wellness practice", "wellness", "reiki", "breathwork", "mindfulness"],
    },
    {
        "key": "beauty_service",
        "label": "Beauty Service",
        "starter_pages": ["Home", "Services", "About", "Gallery", "Contact"],
        "keywords": ["salon", "barber", "spa", "esthetician", "nail studio", "beauty", "hair stylist", "lash", "makeup artist"],
    },
    {
        "key": "fitness_service",
        "label": "Fitness Service",
        "starter_pages": ["Home", "Programs", "About", "Schedule", "Contact"],
        "keywords": ["gym", "yoga", "pilates", "trainer", "fitness studio", "fitness", "workout", "personal training", "crossfit"],
    },
    {
        "key": "hospitality_service",
        "label": "Hospitality Service",
        "starter_pages": ["Home", "Stay", "About", "Gallery", "Contact"],
        "keywords": ["hotel", "inn", "lodge", "bed and breakfast", "hospitality", "bnb", "guest house", "vacation rental"],
    },
    {
        "key": "professional_service",
        "label": "Professional Service",
        "starter_pages": ["Home", "Services", "About", "Process", "Contact"],
        "keywords": ["consultant", "consulting", "agency", "b2b services", "business services", "advisory", "strategy", "operations"],
    },
    {
        "key": "creative_service",
        "label": "Creative Service",
        "starter_pages": ["Home", "Services", "About", "Work", "Contact"],
        "keywords": ["designer", "illustrator", "creative studio", "artist for hire", "creative", "brand designer", "copywriter"],
    },
    {
        "key": "service_portfolio",
        "label": "Service & Portfolio",
        "starter_pages": ["Home", "Services", "Portfolio", "About", "Contact"],
        "keywords": ["photographer", "videographer", "architect", "interior designer", "tattoo artist", "portfolio", "studio portfolio"],
    },
    {
        "key": "event_service",
        "label": "Event Service",
        "starter_pages": ["Home", "Services", "Packages", "Gallery", "Contact"],
        "keywords": ["event planner", "wedding planner", "dj", "venue styling", "events", "planner", "coordinator", "florist"],
    },
    {
        "key": "automotive_service",
        "label": "Automotive Service",
        "starter_pages": ["Home", "Services", "About", "FAQs", "Contact"],
        "keywords": ["auto repair", "mechanic", "detailing", "tire shop", "automotive", "oil change", "car wash"],
    },
    {
        "key": "pet_service",
        "label": "Pet Service",
        "starter_pages": ["Home", "Services", "About", "FAQs", "Contact"],
        "keywords": ["dog grooming", "pet sitting", "boarding", "training", "pet service", "dog walker", "groomer"],
    },
    {
        "key": "education_service",
        "label": "Education Service",
        "starter_pages": ["Home", "Programs", "About", "FAQs", "Contact"],
        "keywords": ["tutor", "academy", "music lessons", "coach", "course business", "education", "classes", "lessons"],
    },
    {
        "key": "nonprofit_or_community_organization",
        "label": "Nonprofit or Community Organization",
        "starter_pages": ["Home", "About", "Programs", "Get Involved", "Contact"],
        "keywords": ["nonprofit", "community organization", "foundation", "ministry", "charity", "community", "church", "mission"],
    },
    {
        "key": "product_business",
        "label": "Product Business",
        "starter_pages": ["Home", "Shop", "About", "FAQs", "Contact"],
        "keywords": ["shop", "boutique", "store", "ecommerce brand", "product line", "ecommerce", "retail", "products"],
    },
)

IMAGE_PAGE_TITLES = {"Gallery", "Listings", "Portfolio", "Shop", "Stay", "Work"}


def _normalize_text(value: str) -> str:
    return " ".join("".join(char if char.isalnum() else " " for char in str(value or "").lower()).split())


def get_site_profile_type_definition(key: str | None) -> SiteProfileTypeDefinition | None:
    for definition in SITE_PROFILE_TYPE_DEFINITIONS:
        if definition["key"] == key:
            return definition
    return None


def get_site_profile_type_label(key: str | None) -> str:
    definition = get_site_profile_type_definition(key)
    return definition["label"] if definition else ""


def site_profile_type_page_titles(key: str | None) -> list[str]:
    definition = get_site_profile_type_definition(key)
    return list(definition["starter_pages"]) if definition else []


def page_template_for_title(title: str) -> str:
    normalized = str(title or "").strip()
    if normalized == "Home":
        return "home"
    if normalized == "Contact":
        return "contact"
    if normalized in IMAGE_PAGE_TITLES:
        return "media"
    return "content"


def page_path_for_title(title: str) -> str:
    normalized = "-".join(str(title or "").strip().lower().split())
    if normalized == "home":
        return "/"
    return f"/{normalized}"


def site_profile_type_pages(key: str | None) -> list[DefaultPageDefinition]:
    return [
        DefaultPageDefinition(
            title=title,
            path=page_path_for_title(title),
            template=page_template_for_title(title),
        )
        for title in site_profile_type_page_titles(key)
    ]


def site_profile_type_templates(key: str | None) -> list[str]:
    templates: list[str] = []
    for page in site_profile_type_pages(key):
        if page.template not in templates:
            templates.append(page.template)
    return templates


def infer_site_profile_type_key(*values: str | None) -> str:
    haystack = _normalize_text(" ".join(value for value in values if value))
    if not haystack:
        return ""

    best_key = ""
    best_score = 0
    for definition in SITE_PROFILE_TYPE_DEFINITIONS:
        score = 0
        for keyword in definition["keywords"]:
            normalized_keyword = _normalize_text(keyword)
            if normalized_keyword and normalized_keyword in haystack:
                score += 3 if " " in normalized_keyword else 1
        if score > best_score:
            best_score = score
            best_key = definition["key"]
    return best_key
