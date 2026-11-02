"""The reusable wardrobe, without reading any customer site or database."""
from app.cms.design_families import DESIGN_FAMILIES
from app.cms.starters import STARTERS


def starter_catalog() -> list[dict]:
    result = []
    for starter in STARTERS.values():
        family = DESIGN_FAMILIES.get(starter.family_key or "")
        result.append({
            "key": starter.key, "label": starter.label, "business_type": starter.site_profile_type,
            "family": {**family.model_dump(mode="json"), "footer": family.footer.model_dump(mode="json", exclude_unset=True)} if family else None,
            "pages": [{"title": page.title, "path": page.path, "template": page.template,
                       "sections": [{"layout": section.layout, **section.settings()} for section in page.sections]}
                      for page in starter.pages],
        })
    return result
