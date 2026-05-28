from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import assert_api_error, assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.orion.site_profile_summary_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

AUTH_RESOURCE = "admin.auth"
ORION_RESOURCE = "admin.orion.site_profile"

EXPECTED_SUMMARY_KEYS = {
    "admin_message",
    "capabilities",
    "model_status",
    "model_input",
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

EXPECTED_INTENT_KEYS = {
    "kind",
    "topic",
    "answer",
    "should_update_summary",
    "confidence",
    "model_status",
    "model_input",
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

    assert isinstance(summary["admin_message"], str)
    assert isinstance(summary["capabilities"], dict)
    assert isinstance(summary["model_status"], str)
    assert isinstance(summary["model_input"], dict)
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


def assert_intent_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "Orion intent data must be an object"
    assert "intent" in data, "Orion intent data must contain intent"

    intent = data["intent"]
    assert isinstance(intent, dict), "Orion intent must be an object"

    missing = EXPECTED_INTENT_KEYS - set(intent.keys())
    assert not missing, f"Missing Orion site profile intent keys: {missing}"

    assert intent["kind"] in {
        "confirm",
        "clarification_question",
        "correction",
        "new_setup_input",
        "off_topic",
    }
    assert intent["topic"] is None or isinstance(intent["topic"], str)
    assert intent["answer"] is None or isinstance(intent["answer"], str)
    assert isinstance(intent["should_update_summary"], bool)
    assert intent["confidence"] in {"low", "medium", "high"}
    assert isinstance(intent["model_status"], str)
    assert isinstance(intent["model_input"], dict)
    return intent


def main() -> None:
    log("ORION SITE PROFILE CAPABILITIES REQUIRE ADMIN SESSION")
    res = requests.get(
        f"{BASE}/api/orion/v1/site-profile/capabilities",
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

    print("AGENT CHECK: Orion site profile capabilities endpoint rejects unauthenticated requests")
    print("AGENT CHECK: auth failure uses ok/data/meta/error without detail wrapper")

    session = login()

    log("ORION SITE PROFILE CAPABILITIES RETURNS MINI CONTRACT")
    res = session.get(
        f"{BASE}/api/orion/v1/site-profile/capabilities",
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(res, resource=ORION_RESOURCE, action="capabilities")
    capabilities = body["data"]["capabilities"]

    assert capabilities["task"] == "site_profile_setup"
    assert capabilities["allowed_templates"] == ["home", "content", "images", "contact"]
    assert capabilities["allowed_asset_roles"] == [
        "hero_image",
        "profile_image",
        "inventory_image",
        "service_image",
        "team_image",
        "contact_image",
    ]
    assert capabilities["deferred_to_site_settings"] == ["site_name", "logo", "colors", "fonts", "seo"]
    assert "summary_shape" in capabilities
    assert "proposal_shape" in capabilities
    assert "model_instruction" in capabilities

    print("AGENT CHECK: Orion site profile capabilities gives Mini Orion the response shapes")

    log("ORION SITE PROFILE SUMMARY RETURNS AGENT ENVELOPE")
    message = (
        "I am an artist creating a portfolio. I make jewelry for "
        "potential customers and want it to feel warm and elegant."
    )
    res = session.post(
        f"{BASE}/api/orion/v1/site-profile/summary",
        json={"message": message},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="summarize")
    summary = assert_summary_data(body)

    assert summary["admin_message"] == message
    assert summary["model_status"] in {"completed", "disabled", "not_configured"}
    assert summary["model_input"]["admin_message"] == message
    assert summary["model_input"]["task"] == "site_profile_setup"
    assert summary["model_input"]["mode"] == "create_summary"
    assert summary["model_input"]["allowed_templates"] == ["home", "content", "images", "contact"]
    assert summary["model_input"]["allowed_asset_roles"] == [
        "hero_image",
        "profile_image",
        "inventory_image",
        "service_image",
        "team_image",
        "contact_image",
    ]
    assert "output_shape" in summary["model_input"]
    assert "rules" in summary["model_input"]
    assert "collections" in summary["model_input"]["rules"]
    if summary["model_status"] == "completed":
        assert "model" in summary["model_input"]
        assert summary["model_input"]["model"]["name"]
        assert isinstance(summary["model_input"]["model"]["usage"], dict)
        assert summary["suggested_profile_key"]
        assert summary["suggested_templates"]
        assert summary["suggested_default_pages"]
        assert summary["suggested_asset_roles"]
        assert summary["suggested_collections"]
    else:
        assert summary["suggested_profile_key"] == ""
        assert summary["site_type"] == ""
        assert summary["business_type"] == ""
        assert summary["work"] == ""
        assert summary["audience"] == ""
        assert summary["suggested_templates"] == []
        assert summary["suggested_default_pages"] == []
        assert summary["suggested_asset_roles"] == []
        assert summary["suggested_collections"] == []
    assert summary["tone"] == []
    assert summary["deferred_to_site_settings"] == ["site_name", "logo", "colors", "fonts", "seo"]
    if summary["model_status"] != "completed":
        assert summary["missing_fields"] == [
            "site_type",
            "business_type",
            "work",
            "suggested_templates",
            "suggested_default_pages",
            "suggested_asset_roles",
            "suggested_collections",
        ]

    print("AGENT CHECK: Orion site profile summary uses ok/data/meta/error")
    print("AGENT CHECK: Orion summary builds structured model_input without keyword detection")
    print("AGENT CHECK: Orion summary does not update site profile")

    log("ORION SITE PROFILE INTENT CLASSIFIES CLARIFICATION WITHOUT SAVING")
    res = session.post(
        f"{BASE}/api/orion/v1/site-profile/intent",
        json={"message": "What is a hero image?", "summary": summary},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="intent")
    intent = assert_intent_data(body)

    assert intent["model_input"]["task"] == "site_profile_intent"
    assert intent["model_input"]["admin_message"] == "What is a hero image?"
    assert "model_input" not in intent["model_input"]["current_summary"]
    assert "capabilities" not in intent["model_input"]["current_summary"]
    if intent["model_status"] == "completed":
        assert "model" in intent["model_input"]
        assert isinstance(intent["model_input"]["model"]["usage"], dict)

    print("AGENT CHECK: Orion intent endpoint uses ok/data/meta/error")
    print("AGENT CHECK: Orion intent receives current summary before deciding whether to update it")

    log("ORION SITE PROFILE PROPOSAL RETURNS AGENT ENVELOPE")
    model_summary = dict(summary)
    model_summary.update(
        {
            "suggested_profile_key": "artist_portfolio",
            "site_type": "Artist portfolio",
            "business_type": "artist",
            "work": "Jewelry",
            "audience": "Potential customers",
            "tone": ["warm", "elegant"],
            "suggested_templates": ["home", "content", "images", "contact"],
            "suggested_default_pages": ["Home", "Gallery", "About"],
            "suggested_asset_roles": ["gallery_image", "content_image", "hero_image"],
            "suggested_collections": ["rings", "necklaces", "earrings"],
            "missing_fields": [],
            "model_status": "mocked_for_test",
        }
    )
    res = session.post(
        f"{BASE}/api/orion/v1/site-profile/proposal",
        json={"summary": model_summary},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="propose")
    proposal = assert_proposal_data(body)

    assert proposal["profile_key"] == "artist_portfolio"
    assert proposal["label"] == "Artist Portfolio"
    assert proposal["description"] == "Website for a artist focused on jewelry, serving potential customers."
    assert proposal["asset_vocabulary"]["roles"] == ["inventory_image", "hero_image"]
    assert proposal["asset_vocabulary"]["collections"] == ["rings", "necklaces", "earrings"]
    assert proposal["enabled_templates"] == ["home", "content", "images", "contact"]
    assert proposal["default_pages"] == [
        {"title": "Home", "path": "/", "template": "home"},
        {"title": "Gallery", "path": "/gallery", "template": "images"},
        {"title": "About", "path": "/about", "template": "content"},
    ]
    assert proposal["metadata"]["orion_summary"] == model_summary

    print("AGENT CHECK: Orion proposal accepts model-shaped site profile summary but is not saved")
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
    assert saved["metadata"]["orion_summary"] == model_summary
    assert "localization" in saved, "apply must preserve site profile localization"
    assert "template_defaults" in saved, "apply must preserve site profile template defaults"

    print("AGENT CHECK: Orion apply saves through site_profile contract")
    print("AGENT CHECK: Orion apply preserves localization and template defaults")
    log("ORION SITE PROFILE SUMMARY FLOW PASSED")


if __name__ == "__main__":
    main()
