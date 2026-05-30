from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileCapabilities, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import (
    compact_site_profile_summary_context,
    sanitize_missing_fields,
    string_list,
    string_value,
)
from app.services.orion.site_profile.capabilities import get_site_profile_capabilities
from app.services.site_profile._vocabulary import sanitize_asset_roles


SITE_PROFILE_MODEL_SYSTEM_PROMPT = (
    "You are an Orion setup assistant. Your job is to convert one admin message "
    "into a safe site_profile proposal draft JSON object. You do not save data. "
    "You do not design pages. You do not ask follow-up questions in this response. "
    "You only fill the requested JSON shape using the provided task object. "
    "Return JSON only. Do not include markdown. Keep JSON keys and enum values "
    "in English."
)

SITE_PROFILE_PROPOSAL_DRAFT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "profile_key",
        "label",
        "description",
        "asset_vocabulary",
        "enabled_templates",
        "default_pages",
        "agent_notes",
        "metadata",
        "missing_fields",
    ],
    "properties": {
        "profile_key": {
            "type": "string",
            "description": "Snake_case setup identifier such as artist_portfolio or plumbing_services.",
        },
        "label": {
            "type": "string",
            "description": "Human-readable setup label for the admin.",
        },
        "description": {
            "type": "string",
            "description": "Short plain-language description of the site setup.",
        },
        "asset_vocabulary": {
            "type": "object",
            "additionalProperties": False,
            "required": ["roles", "collections"],
            "properties": {
                "roles": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": [
                            "hero_image",
                            "profile_image",
                            "inventory_image",
                            "service_image",
                            "team_image",
                            "contact_image",
                        ],
                    },
                    "description": "Snake_case image/file usage labels chosen from allowed_asset_roles.",
                },
                "collections": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Snake_case content or asset groups such as sculptures or completed_projects.",
                },
            },
        },
        "enabled_templates": {
            "type": "array",
            "items": {"type": "string", "enum": ["home", "content", "images", "contact"]},
        },
        "default_pages": {
            "type": "array",
            "description": (
                "Complete current starter page list. During revise_summary mode, "
                "preserve existing pages unless the admin explicitly adds, removes, "
                "or replaces a starter page."
            ),
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["title", "path", "template"],
                "properties": {
                    "title": {"type": "string"},
                    "path": {"type": "string"},
                    "template": {"type": "string", "enum": ["home", "content", "images", "contact"]},
                },
            },
        },
        "agent_notes": {
            "type": "string",
            "description": "Short internal note explaining why this setup was suggested.",
        },
        "metadata": {
            "type": "object",
            "additionalProperties": False,
            "required": ["site_type", "business_type", "work", "audience"],
            "properties": {
                "site_type": {"type": "string"},
                "business_type": {"type": "string"},
                "work": {"type": "string"},
                "audience": {"type": "string"},
            },
        },
        "missing_fields": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Only fields from this schema that cannot be inferred for Step 01.",
        },
    },
}


def _site_profile_model_input(
    *,
    capabilities: OrionSiteProfileCapabilities,
    admin_message: str,
    current_summary: dict[str, object] | None = None,
) -> dict[str, object]:
    compact_current_summary = compact_site_profile_summary_context(current_summary)
    model_input: dict[str, object] = {
        "task": capabilities.task,
        "mode": "revise_summary" if compact_current_summary else "create_summary",
        "goal": "Create a site_profile proposal draft from the admin message.",
        "allowed_templates": capabilities.allowed_templates,
        "allowed_asset_roles": capabilities.allowed_asset_roles,
        "output_shape": capabilities.summary_shape,
        "api_shape": {
            "profile_key": "string",
            "profile_version": "1",
            "label": "string",
            "description": "string",
            "status": "active",
            "is_active": True,
            "asset_vocabulary": {
                "roles": capabilities.allowed_asset_roles,
                "collections": ["string"],
            },
            "enabled_templates": capabilities.allowed_templates,
            "default_pages": [
                {"title": "string", "path": "string", "template": "home|content|images|contact"}
            ],
            "setup_questions": [],
            "agent_notes": "string",
            "metadata": {},
        },
        "rules": {
            "templates": [
                "Never invent template names.",
                "If the admin needs a landing or main page, use home.",
                (
                    "If the admin needs about, story, services, menu, or general "
                    "information pages, use content."
                ),
                (
                    "If the admin needs galleries, visual work, products, artwork, "
                    "photos, food, spaces, projects, jobs, completed work, "
                    "before-and-after proof, or trust proof, use images."
                ),
                (
                    "If the business offers physical services where completed work, "
                    "examples, projects, before-and-after photos, or trust proof "
                    "would help, include images."
                ),
                "If the admin needs ways to reach the business, use contact.",
            ],
            "default_pages": [
                (
                    "Use human-visible page titles such as Home, Services, "
                    "Gallery, About, Contact, Projects, Menu, Collections."
                ),
                "Do not return template names as page titles.",
            ],
            "asset_roles": [
                "Choose only from allowed_asset_roles. Never invent asset role names.",
                (
                    "Asset roles describe template/block image slots, not business "
                    "categories. The flexible business categories belong in collections."
                ),
                (
                    "Use hero_image for a main page/banner image, profile_image for "
                    "an owner/about/person portrait, inventory_image for things the "
                    "site lists or shows, service_image for service cards or service "
                    "proof, team_image for staff groups, and contact_image for contact "
                    "page support."
                ),
            ],
            "collections": [
                "Describe what content or assets belong to.",
                "Return concrete collection names, not umbrella labels.",
                (
                    "If the admin lists services, products, menu items, project "
                    "types, or work categories, turn those into separate collections."
                ),
                (
                    "For example, a plumber who mentions leak repairs, water heater "
                    "installs, drain cleaning, and emergency plumbing should return "
                    "leak_repairs, water_heater_installs, drain_cleaning, "
                    "emergency_plumbing."
                ),
                (
                    "Prefer concrete reusable business-specific groups such as "
                    "product types, service types, topics, locations, process "
                    "stages, materials, menu groups, or team groups."
                ),
                "Do not put usage labels in collections.",
                "Do not use page, navigation, or system labels as collections.",
                (
                    "Do not return generic labels like service_types, products, "
                    "categories, gallery, pages, or content."
                ),
            ],
            "missing_fields": [
                "Only include fields from output_shape.",
                (
                    "Do not include business_name, site_name, phone, email, "
                    "street_address, logo, colors, fonts, SEO, hours, "
                    "license_info, first_impression, tone, or contact details. "
                    "Those belong to later steps or are optional."
                ),
            ],
            "step_boundary": [
                (
                    "Step 01 is not for branding. Do not ask for or require the "
                    "business name, site name, logo, colors, fonts, SEO, tone, "
                    "or first impression."
                ),
                (
                    "Step 01 should fill only the proposal draft fields that can "
                    "be derived from what the admin does and what kind of website "
                    "we are making."
                ),
            ],
        },
        "admin_message": admin_message,
    }

    if compact_current_summary:
        model_input["current_summary"] = compact_current_summary
        model_input["revision_rules"] = [
            "Use current_summary as the draft to update.",
            "Apply the admin_message as a correction, addition, or confirmation context.",
            "Preserve useful existing fields unless the admin_message changes them.",
            (
                "If the admin asks to add a starter page, add that page to "
                "default_pages and keep the other existing starter pages."
            ),
            (
                "If the admin asks to remove a starter page, remove only that "
                "page from default_pages and keep the other existing starter pages."
            ),
            (
                "If the admin says to add a page back, restore that page to "
                "default_pages and keep the other existing starter pages."
            ),
            (
                "For starter page edits, infer template values from the page title: "
                "Home uses home, Contact uses contact, Gallery/Portfolio/Projects "
                "use images, About/Services/Menu/Baked Goods/general information "
                "pages use content."
            ),
            (
                "Do not turn a starter page edit into a new site type. Keep the "
                "same profile_key, label, description, metadata, asset roles, and "
                "collections unless the admin explicitly changes those fields."
            ),
            "Return the complete updated summary JSON object, not only the changed fields.",
        ]

    return model_input


def _summary_from_proposal_draft_output(
    *,
    admin_message: str,
    capabilities: OrionSiteProfileCapabilities,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteProfileSummary:
    asset_vocabulary = output.get("asset_vocabulary")
    if not isinstance(asset_vocabulary, dict):
        asset_vocabulary = {}

    metadata = output.get("metadata")
    if not isinstance(metadata, dict):
        metadata = {}

    default_pages = output.get("default_pages")
    page_titles = [
        str(page.get("title", "")).strip()
        for page in default_pages
        if isinstance(page, dict) and str(page.get("title", "")).strip()
    ] if isinstance(default_pages, list) else []

    sanitized_roles, _role_warnings = sanitize_asset_roles(
        string_list(asset_vocabulary.get("roles"))
    )

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status=model_status,
        model_input=model_input,
        suggested_profile_key=string_value(output.get("profile_key")),
        site_type=string_value(metadata.get("site_type")),
        business_type=string_value(metadata.get("business_type")),
        work=string_value(metadata.get("work")),
        audience=string_value(metadata.get("audience")),
        tone=[],
        suggested_templates=string_list(output.get("enabled_templates")),
        suggested_default_pages=page_titles,
        suggested_asset_roles=sanitized_roles,
        suggested_collections=string_list(asset_vocabulary.get("collections")),
        deferred_to_site_settings=capabilities.deferred_to_site_settings,
        missing_fields=sanitize_missing_fields(output.get("missing_fields")),
    )


def summarize_site_profile_context(
    message: str,
    current_summary: dict[str, object] | None = None,
) -> OrionSiteProfileSummary:
    capabilities = get_site_profile_capabilities()
    admin_message = str(message or "").strip()
    model_input = _site_profile_model_input(
        capabilities=capabilities,
        admin_message=admin_message,
        current_summary=current_summary,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_proposal_draft",
        json_schema=SITE_PROFILE_PROPOSAL_DRAFT_SCHEMA,
        system_prompt=SITE_PROFILE_MODEL_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        return _summary_from_proposal_draft_output(
            admin_message=admin_message,
            capabilities=capabilities,
            model_input={
                **model_input,
                "model": {
                    "provider": model_result.provider,
                    "name": model_result.model,
                    "usage": model_result.usage,
                },
            },
            output=model_result.output,
            model_status=model_result.status,
        )

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status=model_result.status,
        model_input=model_input,
        deferred_to_site_settings=capabilities.deferred_to_site_settings,
        missing_fields=capabilities.required_summary_fields.copy(),
    )
