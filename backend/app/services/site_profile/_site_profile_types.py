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
        "starter_pages": ["home", "services", "about", "service_area", "contact"],
        "keywords": ["plumber", "plumbing", "hvac", "heating", "cooling", "electrician", "electrical", "landscaper", "landscaping", "cleaner", "cleaning", "contractor", "roofing", "roofer", "handyman", "painter", "remodeling", "renovation"],
    },
    {
        "key": "food_service",
        "label": "Food Service",
        "starter_pages": ["home", "menu", "about", "gallery", "contact"],
        "keywords": ["restaurant", "cafe", "coffee shop", "bakery", "catering", "food truck", "bistro", "eatery", "kitchen", "chef"],
    },
    {
        "key": "legal_service",
        "label": "Legal Service",
        "starter_pages": ["home", "services", "about", "faqs", "contact"],
        "keywords": ["lawyer", "attorney", "law office", "legal", "law firm", "firm", "estate planning", "family law"],
    },
    {
        "key": "financial_service",
        "label": "Financial Service",
        "starter_pages": ["home", "services", "about", "resources", "contact"],
        "keywords": ["accountant", "bookkeeper", "bookkeeping", "tax prep", "tax preparation", "financial advisor", "insurance", "wealth", "cpa", "payroll"],
    },
    {
        "key": "real_estate_service",
        "label": "Real Estate Service",
        "starter_pages": ["home", "services", "about", "listings", "contact"],
        "keywords": ["realtor", "real estate agent", "brokerage", "property management", "real estate", "listing", "listings", "broker"],
    },
    {
        "key": "health_service",
        "label": "Health Service",
        "starter_pages": ["home", "services", "about", "faqs", "contact"],
        "keywords": ["doctor", "dentist", "clinic", "therapy office", "medical", "healthcare", "chiropractor", "orthodontist", "pediatrician", "therapist"],
    },
    {
        "key": "wellness_service",
        "label": "Wellness Service",
        "starter_pages": ["home", "services", "about", "offerings", "contact"],
        "keywords": ["massage", "holistic care", "meditation", "wellness practice", "wellness", "reiki", "breathwork", "mindfulness"],
    },
    {
        "key": "beauty_service",
        "label": "Beauty Service",
        "starter_pages": ["home", "services", "about", "gallery", "contact"],
        "keywords": ["salon", "barber", "spa", "esthetician", "nail studio", "beauty", "hair stylist", "lash", "makeup artist"],
    },
    {
        "key": "fitness_service",
        "label": "Fitness Service",
        "starter_pages": ["home", "programs", "about", "schedule", "contact"],
        "keywords": ["gym", "yoga", "pilates", "trainer", "fitness studio", "fitness", "workout", "personal training", "crossfit"],
    },
    {
        "key": "hospitality_service",
        "label": "Hospitality Service",
        "starter_pages": ["home", "stay", "about", "gallery", "contact"],
        "keywords": ["hotel", "inn", "lodge", "bed and breakfast", "hospitality", "bnb", "guest house", "vacation rental"],
    },
    {
        "key": "professional_service",
        "label": "Professional Service",
        "starter_pages": ["home", "services", "about", "process", "contact"],
        "keywords": ["consultant", "consulting", "agency", "b2b services", "business services", "advisory", "strategy", "operations"],
    },
    {
        "key": "creative_service",
        "label": "Creative Service",
        "starter_pages": ["home", "services", "about", "work", "contact"],
        "keywords": ["designer", "illustrator", "creative studio", "artist for hire", "creative", "brand designer", "copywriter"],
    },
    {
        "key": "service_portfolio",
        "label": "Service & Portfolio",
        "starter_pages": ["home", "services", "portfolio", "about", "contact"],
        "keywords": ["photographer", "videographer", "architect", "interior designer", "tattoo artist", "portfolio", "studio portfolio"],
    },
    {
        "key": "event_service",
        "label": "Event Service",
        "starter_pages": ["home", "services", "packages", "gallery", "contact"],
        "keywords": ["event planner", "wedding planner", "dj", "venue styling", "events", "planner", "coordinator", "florist"],
    },
    {
        "key": "automotive_service",
        "label": "Automotive Service",
        "starter_pages": ["home", "services", "about", "faqs", "contact"],
        "keywords": ["auto repair", "mechanic", "detailing", "tire shop", "automotive", "oil change", "car wash"],
    },
    {
        "key": "pet_service",
        "label": "Pet Service",
        "starter_pages": ["home", "services", "about", "faqs", "contact"],
        "keywords": ["dog grooming", "pet sitting", "boarding", "training", "pet service", "dog walker", "groomer"],
    },
    {
        "key": "education_service",
        "label": "Education Service",
        "starter_pages": ["home", "programs", "about", "faqs", "contact"],
        "keywords": ["tutor", "academy", "music lessons", "coach", "course business", "education", "classes", "lessons"],
    },
    {
        "key": "nonprofit_or_community_organization",
        "label": "Nonprofit or Community Organization",
        "starter_pages": ["home", "about", "programs", "get_involved", "contact"],
        "keywords": ["nonprofit", "community organization", "foundation", "ministry", "charity", "community", "church", "mission"],
    },
    {
        # People who make and show or sell their own work; templates-plan.md (T3).
        "key": "maker_studio",
        "label": "Maker Studio",
        "starter_pages": ["home", "work", "about", "process", "commissions", "contact"],
        "keywords": ["jewelry", "jewellery", "jeweler", "jeweller", "handmade", "hand made", "maker", "artisan", "artist", "potter", "pottery", "ceramics", "ceramicist", "woodworker", "woodworking", "glassblower", "glass artist", "weaver", "weaving", "textile artist", "printmaker", "sculptor", "candle maker", "crafts", "craftsman", "studio art", "art studio", "fine art", "artwork", "paintings", "collage", "collage art", "illustrator"],
    },
    {
        "key": "product_business",
        "label": "Product Business",
        "starter_pages": ["home", "shop", "about", "faqs", "contact"],
        "keywords": ["shop", "boutique", "store", "ecommerce brand", "product line", "ecommerce", "retail", "products"],
    },
)

MEDIA_PAGE_KEYS = {"gallery", "listings", "portfolio", "shop", "stay", "work"}

STARTER_PAGE_FALLBACK_TITLES = {
    "home": "Home",
    "services": "Services",
    "about": "About",
    "service_area": "Service Area",
    "contact": "Contact",
    "menu": "Menu",
    "gallery": "Gallery",
    "faqs": "FAQs",
    "resources": "Resources",
    "listings": "Listings",
    "offerings": "Offerings",
    "programs": "Programs",
    "schedule": "Schedule",
    "stay": "Stay",
    "process": "Process",
    "work": "Work",
    "portfolio": "Portfolio",
    "packages": "Packages",
    "get_involved": "Get Involved",
    "shop": "Shop",
    "commissions": "Commissions",
}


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


def _message_value(messages: dict[str, str] | None, key: str) -> str:
    value = (messages or {}).get(key)
    return value.strip() if isinstance(value, str) else ""


def starter_page_label_message_key(page_key: str) -> str:
    return f"admin.site_profile.starter_setup.pages.{page_key}"


def starter_page_slug_message_key(page_key: str) -> str:
    return f"admin.site_profile.starter_setup.pages.{page_key}.slug"


def site_profile_type_page_titles(
    key: str | None,
    *,
    i18n_messages: dict[str, str] | None = None,
) -> list[str]:
    definition = get_site_profile_type_definition(key)
    return [starter_page_title(page_key, i18n_messages=i18n_messages) for page_key in definition["starter_pages"]] if definition else []


def starter_page_title(page_key: str, *, i18n_messages: dict[str, str] | None = None) -> str:
    normalized = str(page_key or "").strip().lower()
    translated = _message_value(i18n_messages, starter_page_label_message_key(normalized))
    if translated:
        return translated
    return STARTER_PAGE_FALLBACK_TITLES.get(normalized, normalized.replace("_", " ").title())


def page_template_for_key(page_key: str) -> str:
    normalized = str(page_key or "").strip().lower()
    if normalized == "home":
        return "home"
    if normalized == "contact":
        return "contact"
    if normalized in MEDIA_PAGE_KEYS:
        return "media"
    return "content"


def page_path_for_key(page_key: str, *, i18n_messages: dict[str, str] | None = None) -> str:
    normalized = str(page_key or "").strip().lower().replace("_", "-")
    if normalized == "home":
        return "/"
    slug = _message_value(i18n_messages, starter_page_slug_message_key(str(page_key or "").strip().lower()))
    if slug:
        normalized_slug = slug.strip().lower().strip("/")
        return f"/{normalized_slug}" if normalized_slug else "/"
    return f"/{normalized}"


def site_profile_type_pages(
    key: str | None,
    *,
    i18n_messages: dict[str, str] | None = None,
) -> list[DefaultPageDefinition]:
    return [
        DefaultPageDefinition(
            title=starter_page_title(page_key, i18n_messages=i18n_messages),
            path=page_path_for_key(page_key, i18n_messages=i18n_messages),
            template=page_template_for_key(page_key),
        )
        for page_key in (get_site_profile_type_definition(key) or {}).get("starter_pages", [])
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
