from __future__ import annotations

from typing import Any

from tests.api.public.site_profile.contract import assert_site_profile_contract



def assert_site_profile_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "site profile response data must be an object"
    assert_site_profile_contract(data)
    return data



def site_profile_update_payload(site_profile: dict[str, Any]) -> dict[str, Any]:
    return {
        "profile_key": site_profile["profile_key"],
        "profile_version": site_profile["profile_version"],
        "label": site_profile["label"],
        "description": site_profile["description"],
        "status": site_profile["status"],
        "is_active": site_profile["is_active"],
        "media_vocabulary": site_profile["media_vocabulary"],
        "localization": site_profile["localization"],
        "enabled_templates": site_profile["enabled_templates"],
        "default_pages": site_profile["default_pages"],
        "template_defaults": site_profile["template_defaults"],
        "setup_questions": site_profile["setup_questions"],
        "agent_notes": site_profile["agent_notes"],
        "metadata": site_profile["metadata"],
    }



def assert_site_profile_matches_payload(
    site_profile: dict[str, Any],
    expected_payload: dict[str, Any],
) -> None:
    for field in (
        "profile_key",
        "profile_version",
        "label",
        "description",
        "status",
        "is_active",
        "media_vocabulary",
        "localization",
        "enabled_templates",
        "default_pages",
        "template_defaults",
        "setup_questions",
        "agent_notes",
        "metadata",
    ):
        assert site_profile[field] == expected_payload[field], (
            f"Expected {field} to match updated site profile payload"
        )
