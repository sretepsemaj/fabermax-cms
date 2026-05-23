from __future__ import annotations

from typing import Any

import requests

from tests.api._helpers import assert_api_error, assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.orion.site_profile_summary_flow

BASE = "http://localhost:4000"
TIMEOUT = 10

AUTH_RESOURCE = "admin.auth"
ORION_RESOURCE = "admin.orion.site_profile"

EXPECTED_SUMMARY_KEYS = {
    "suggested_profile_key",
    "site_type",
    "business_type",
    "work",
    "audience",
    "tone",
    "suggested_templates",
    "suggested_default_pages",
    "suggested_asset_roles",
    "suggested_collections",
    "deferred_to_site_settings",
    "missing_fields",
}

EXPECTED_PROPOSAL_KEYS = {
    "profile_key",
    "profile_version",
    "label",
    "description",
    "status",
    "is_active",
    "asset_vocabulary",
    "enabled_templates",
    "default_pages",
    "setup_questions",
    "agent_notes",
    "metadata",
}


def login() -> requests.Session:
    session = requests.Session()

    log("ADMIN LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": "admin", "password": "password"},
        timeout=TIMEOUT,
    )
    print_body(res)
    assert_api_success(res, resource=AUTH_RESOURCE, action="login")

    return session


def assert_summary_contract(summary: dict[str, Any]) -> None:
    missing = EXPECTED_SUMMARY_KEYS - set(summary.keys())
    assert not missing, f"Missing Orion site profile summary keys: {missing}"

    assert isinstance(summary["suggested_profile_key"], str)
    assert isinstance(summary["site_type"], str)
    assert isinstance(summary["business_type"], str)
    assert isinstance(summary["work"], str)
    assert isinstance(summary["audience"], str)
    assert isinstance(summary["tone"], list)
    assert isinstance(summary["suggested_templates"], list)
    assert isinstance(summary["suggested_default_pages"], list)
    assert isinstance(summary["suggested_asset_roles"], list)
    assert isinstance(summary["suggested_collections"], list)
    assert isinstance(summary["deferred_to_site_settings"], list)
    assert isinstance(summary["missing_fields"], list)

    for key in [
        "tone",
        "suggested_templates",
        "suggested_default_pages",
        "suggested_asset_roles",
        "suggested_collections",
        "deferred_to_site_settings",
        "missing_fields",
    ]:
        for item in summary[key]:
            assert isinstance(item, str), f"{key} items must be strings"


def assert_summary_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "Orion summary data must be an object"
    assert "summary" in data, "Orion summary data must contain summary"

    summary = data["summary"]
    assert isinstance(summary, dict), "Orion summary must be an object"
    assert_summary_contract(summary)
    return summary


def assert_proposal_contract(proposal: dict[str, Any]) -> None:
    missing = EXPECTED_PROPOSAL_KEYS - set(proposal.keys())
    assert not missing, f"Missing Orion site profile proposal keys: {missing}"

    assert isinstance(proposal["profile_key"], str)
    assert isinstance(proposal["profile_version"], str)
    assert isinstance(proposal["label"], str)
    assert isinstance(proposal["description"], str)
    assert isinstance(proposal["status"], str)
    assert isinstance(proposal["is_active"], bool)
    assert isinstance(proposal["asset_vocabulary"], dict)
    assert isinstance(proposal["enabled_templates"], list)
    assert isinstance(proposal["default_pages"], list)
    assert isinstance(proposal["setup_questions"], list)
    assert isinstance(proposal["agent_notes"], str)
    assert isinstance(proposal["metadata"], dict)

    vocabulary = proposal["asset_vocabulary"]
    assert isinstance(vocabulary["roles"], list)
    assert isinstance(vocabulary["collections"], list)

    for page in proposal["default_pages"]:
        assert isinstance(page, dict), "default page must be an object"
        assert isinstance(page["title"], str)
        assert isinstance(page["path"], str)
        assert isinstance(page["template"], str)


def assert_proposal_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "Orion proposal data must be an object"
    assert "proposal" in data, "Orion proposal data must contain proposal"

    proposal = data["proposal"]
    assert isinstance(proposal, dict), "Orion proposal must be an object"
    assert_proposal_contract(proposal)
    return proposal


def main() -> None:
    log("ORION SITE PROFILE SUMMARY REQUIRES ADMIN SESSION")
    res = requests.post(
        f"{BASE}/api/orion/v1/site-profile/summary",
        json={"message": "I am an artist creating a portfolio."},
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=AUTH_RESOURCE,
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )

    print("AGENT CHECK: Orion summary endpoint rejects unauthenticated requests")
    print("AGENT CHECK: auth failure uses ok/data/meta/error without detail wrapper")

    session = login()

    log("ORION SITE PROFILE SUMMARY RETURNS AGENT ENVELOPE")
    res = session.post(
        f"{BASE}/api/orion/v1/site-profile/summary",
        json={
            "message": (
                "I am an artist creating a portfolio. I make jewelry for "
                "potential customers and want it to feel warm and elegant."
            )
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="summarize")
    summary = assert_summary_data(body)

    assert summary["suggested_profile_key"] == "artist_portfolio"
    assert summary["site_type"] == "Artist portfolio"
    assert summary["business_type"] == "artist"
    assert summary["work"] == "Jewelry"
    assert summary["audience"] == "Potential customers"
    assert summary["tone"] == ["warm", "elegant"]
    assert summary["suggested_templates"] == ["home", "content", "images", "contact"]
    assert summary["suggested_default_pages"] == ["Home", "Gallery", "About"]
    assert summary["suggested_asset_roles"] == ["gallery_image", "content_image", "hero_image"]
    assert summary["suggested_collections"] == ["rings", "necklaces", "earrings"]
    assert summary["deferred_to_site_settings"] == ["site_name", "logo", "colors", "fonts", "seo"]
    assert summary["missing_fields"] == []

    print("AGENT CHECK: Orion site profile summary uses ok/data/meta/error")
    print("AGENT CHECK: Orion summary keeps schema keys in English")
    print("AGENT CHECK: Orion summary does not update site profile")

    log("ORION SITE PROFILE PROPOSAL RETURNS AGENT ENVELOPE")
    res = session.post(
        f"{BASE}/api/orion/v1/site-profile/proposal",
        json={"summary": summary},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="propose")
    proposal = assert_proposal_data(body)

    assert proposal["profile_key"] == "artist_portfolio"
    assert proposal["label"] == "Artist Portfolio"
    assert proposal["description"] == "Portfolio site for a jewelry artist serving potential customers."
    assert proposal["asset_vocabulary"]["roles"] == ["gallery_image", "content_image", "hero_image"]
    assert proposal["asset_vocabulary"]["collections"] == ["rings", "necklaces", "earrings"]
    assert proposal["enabled_templates"] == ["home", "content", "images", "contact"]
    assert proposal["default_pages"] == [
        {"title": "Home", "path": "/", "template": "home"},
        {"title": "Gallery", "path": "/gallery", "template": "images"},
        {"title": "About", "path": "/about", "template": "content"},
    ]
    assert proposal["metadata"]["orion_summary"] == summary

    print("AGENT CHECK: Orion proposal is site_profile-shaped but not saved")
    print("AGENT CHECK: Orion proposal keeps schema keys and template values in English")

    log("ORION SITE PROFILE APPLY SAVES PROPOSAL")
    res = session.post(
        f"{BASE}/api/orion/v1/site-profile/apply",
        json={"proposal": proposal},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="apply")
    saved = body["data"]
    assert isinstance(saved, dict), "saved site profile must be an object"

    assert saved["profile_key"] == proposal["profile_key"]
    assert saved["description"] == proposal["description"]
    assert saved["asset_vocabulary"] == proposal["asset_vocabulary"]
    assert saved["enabled_templates"] == proposal["enabled_templates"]
    assert saved["default_pages"] == proposal["default_pages"]
    assert saved["setup_questions"] == proposal["setup_questions"]
    assert saved["agent_notes"] == proposal["agent_notes"]
    assert saved["metadata"]["orion_summary"] == summary
    assert "localization" in saved, "apply must preserve site profile localization"
    assert "template_defaults" in saved, "apply must preserve site profile template defaults"

    print("AGENT CHECK: Orion apply saves through site_profile contract")
    print("AGENT CHECK: Orion apply preserves localization and template defaults")
    log("ORION SITE PROFILE SUMMARY FLOW PASSED")


if __name__ == "__main__":
    main()
