from __future__ import annotations

from app.schemas.orion import OrionSiteProfileCapabilities, OrionSiteProfileSummary


def get_site_profile_capabilities() -> OrionSiteProfileCapabilities:
    return OrionSiteProfileCapabilities(
        task="site_profile_setup",
        goal=(
            "Understand what kind of website the admin is building and prepare "
            "a site profile summary that can become a site_profile proposal."
        ),
        summary_shape={
            "suggested_profile_key": "string",
            "site_type": "string",
            "business_type": "string",
            "work": "string",
            "audience": "string",
            "tone": ["string"],
            "suggested_templates": ["string"],
            "suggested_default_pages": ["string"],
            "suggested_asset_roles": ["string"],
            "suggested_collections": ["string"],
            "deferred_to_site_settings": ["string"],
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
                "roles": ["string"],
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
            "Return a site profile summary JSON object only. Keep JSON keys, "
            "template values, asset role values, and collection values in English. "
            "Use only allowed template values. Put unknown required fields in "
            "missing_fields instead of guessing."
        ),
    )


def summarize_site_profile_context(message: str) -> OrionSiteProfileSummary:
    capabilities = get_site_profile_capabilities()
    admin_message = str(message or "").strip()

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status="not_configured",
        model_input={
            "task": capabilities.task,
            "goal": capabilities.goal,
            "admin_message": admin_message,
            "capabilities": capabilities.model_dump(),
        },
        deferred_to_site_settings=capabilities.deferred_to_site_settings,
        missing_fields=capabilities.required_summary_fields.copy(),
    )
