from __future__ import annotations

from typing import get_args

from app.schemas.media_vocabulary import MediaRole

# Site profiles may use every media role; the media domain owns the list.
ALLOWED_SITE_PROFILE_MEDIA_ROLES = list(get_args(MediaRole))

MEDIA_ROLE_ALIASES = {
    "hero": "home_image",
    "hero_image": "home_image",
    "hero_photo": "home_image",
    "banner_image": "home_image",
    "home": "home_image",
    "home_photo": "home_image",
    "about_image": "content_image",
    "about_portrait": "content_image",
    "artist_image": "content_image",
    "content": "content_image",
    "owner_image": "content_image",
    "portrait_image": "content_image",
    "profile_image": "content_image",
    "profile_photo": "content_image",
    "contact_banner_image": "contact_image",
    "contact_photo": "contact_image",
    "artwork_image": "media_image",
    "before_after_image": "media_image",
    "catalog_image": "media_image",
    "dry_good_image": "media_image",
    "featured_baked_item_photo": "media_image",
    "featured_piece": "media_image",
    "featured_piece_image": "media_image",
    "gallery_image": "media_image",
    "images_image": "media_image",
    "inventory_image": "media_image",
    "inventory_photo": "media_image",
    "media": "media_image",
    "brand_logo": "site_logo",
    "branding_logo": "site_logo",
    "logo": "site_logo",
    "site_logo": "site_logo",
    "plant_image": "media_image",
    "product_image": "media_image",
    "product_photo": "media_image",
    "project_image": "media_image",
    "project_photo": "media_image",
    "service_image": "content_image",
    "service_photo": "content_image",
}


def normalize_media_role(value: str) -> str:
    normalized = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    return MEDIA_ROLE_ALIASES.get(normalized, normalized)


def sanitize_media_roles(values: list[str]) -> tuple[list[str], list[str]]:
    warnings: list[str] = []
    sanitized: list[str] = []
    allowed = set(ALLOWED_SITE_PROFILE_MEDIA_ROLES)

    for value in values:
        original = str(value or "").strip()
        if not original:
            continue

        normalized = normalize_media_role(original)
        if normalized not in allowed:
            warnings.append(f"Removed unsupported media role: {original}")
            continue

        if normalized != original:
            warnings.append(f"Mapped media role {original} to {normalized}")
        if normalized not in sanitized:
            sanitized.append(normalized)

    return sanitized, warnings
