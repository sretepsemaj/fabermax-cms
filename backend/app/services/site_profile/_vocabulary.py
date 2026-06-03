from __future__ import annotations


ALLOWED_SITE_PROFILE_ASSET_ROLES = [
    "hero_image",
    "profile_image",
    "inventory_image",
    "service_image",
    "team_image",
    "contact_image",
    "project_image"
]

ASSET_ROLE_ALIASES = {
    "about_image": "profile_image",
    "about_portrait": "profile_image",
    "artist_image": "profile_image",
    "owner_image": "profile_image",
    "portrait_image": "profile_image",
    "profile_photo": "profile_image",
    "staff_image": "team_image",
    "team_photo": "team_image",
    "contact_banner_image": "contact_image",
    "contact_photo": "contact_image",
    "before_after_image": "service_image",
    "service_photo": "service_image",
    "artwork_image": "inventory_image",
    "catalog_image": "inventory_image",
    "content_image": "inventory_image",
    "dry_good_image": "inventory_image",
    "featured_baked_item_photo": "inventory_image",
    "featured_piece": "inventory_image",
    "featured_piece_image": "inventory_image",
    "gallery_image": "inventory_image",
    "inventory_photo": "inventory_image",
    "plant_image": "inventory_image",
    "product_image": "inventory_image",
    "product_photo": "inventory_image",
    "project_image": "project_image",
}


def normalize_asset_role(value: str) -> str:
    normalized = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    return ASSET_ROLE_ALIASES.get(normalized, normalized)


def sanitize_asset_roles(values: list[str]) -> tuple[list[str], list[str]]:
    warnings: list[str] = []
    sanitized: list[str] = []
    allowed = set(ALLOWED_SITE_PROFILE_ASSET_ROLES)

    for value in values:
        original = str(value or "").strip()
        if not original:
            continue

        normalized = normalize_asset_role(original)
        if normalized not in allowed:
            warnings.append(f"Removed unsupported asset role: {original}")
            continue

        if normalized != original:
            warnings.append(f"Mapped asset role {original} to {normalized}")
        if normalized not in sanitized:
            sanitized.append(normalized)

    return sanitized, warnings
