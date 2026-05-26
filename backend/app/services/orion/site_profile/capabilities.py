from __future__ import annotations

from app.schemas.orion import OrionSiteProfileCapabilities
from app.services.orion.site_profile.vocabulary import ALLOWED_SITE_PROFILE_ASSET_ROLES


def get_site_profile_capabilities() -> OrionSiteProfileCapabilities:
    return OrionSiteProfileCapabilities(
        task="site_profile_setup",
        goal=(
            "Prepare a site_profile-shaped setup proposal from what the admin does "
            "and what kind of website we are building."
        ),
        summary_shape={
            "profile_key": "string",
            "label": "string",
            "description": "string",
            "asset_vocabulary": {
                "roles": ALLOWED_SITE_PROFILE_ASSET_ROLES,
                "collections": ["string"],
            },
            "enabled_templates": ["home|content|images|contact"],
            "default_pages": [
                {"title": "string", "path": "string", "template": "home|content|images|contact"}
            ],
            "agent_notes": "string",
            "metadata": {
                "site_type": "string",
                "business_type": "string",
                "work": "string",
                "audience": "string",
            },
            "missing_fields": ["string"],
        },
        proposal_shape={
            "profile_key": "string",
            "profile_version": "string",
            "label": "string",
            "description": "string",
            "status": "string",
            "is_active": "boolean",
            "asset_vocabulary": {
                "roles": ALLOWED_SITE_PROFILE_ASSET_ROLES,
                "collections": ["string"],
            },
            "enabled_templates": ["string"],
            "default_pages": [
                {"title": "string", "path": "string", "template": "string"}
            ],
            "setup_questions": [
                {"key": "string", "question": "string", "examples": ["string"]}
            ],
            "agent_notes": "string",
            "metadata": {},
        },
        allowed_templates=["home", "content", "images", "contact"],
        allowed_asset_roles=ALLOWED_SITE_PROFILE_ASSET_ROLES,
        required_summary_fields=[
            "site_type",
            "business_type",
            "work",
            "suggested_templates",
            "suggested_default_pages",
            "suggested_asset_roles",
            "suggested_collections",
        ],
        deferred_to_site_settings=["site_name", "logo", "colors", "fonts", "seo"],
        model_instruction=(
            "Return a site profile proposal draft JSON object only. Keep JSON keys, "
            "template values, asset role values, and collection values in English. "
            "Use only allowed template values and allowed asset role values. Focus "
            "on the fields the site_profile API will actually save."
        ),
    )
