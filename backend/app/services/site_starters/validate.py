"""Reject broken recipes before a starter writes any pages."""
from app.cms.design_families import DESIGN_FAMILIES
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.starters import SiteStarter
from app.services.errors import DomainError


def validate_starter(starter: SiteStarter) -> None:
    paths = [page.path for page in starter.pages]
    invalid = len(paths) != len(set(paths))
    invalid |= starter.family_key is not None and starter.family_key not in DESIGN_FAMILIES
    for page in starter.pages:
        invalid |= page.template not in {"home", "content", "contact", "media"}
        invalid |= bool(page.sections) and page.template == "media"
        for section in page.sections:
            layout = BUILTIN_LAYOUTS.get(section.layout)
            invalid |= layout is None or section.variant not in {v.key for v in layout.variants}
    if invalid:
        raise DomainError(code="STARTER_INVALID", message="The starter contains an invalid recipe or design reference.")
