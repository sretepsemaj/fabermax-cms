from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import assert_api_error, assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.orion.site_summary_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

AUTH_RESOURCE = "admin.auth"
ORION_RESOURCE = "admin.orion.site"

EXPECTED_SUMMARY_KEYS = {
    "admin_message",
    "capabilities",
    "model_status",
    "model_input",
    "site_name",
    "short_description",
    "logo_preference",
    "style_words",
    "color_preferences",
    "font_preference",
    "seo_title",
    "seo_description",
    "missing_fields",
}

EXPECTED_PROPOSAL_KEYS = {
    "site_name",
    "site_name_font",
    "logo_path",
    "primary_font",
    "theme",
    "default_seo_title",
    "default_seo_description",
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
    assert not missing, f"Missing Orion site summary keys: {missing}"

    assert isinstance(summary["admin_message"], str)
    assert isinstance(summary["capabilities"], dict)
    assert isinstance(summary["model_status"], str)
    assert isinstance(summary["model_input"], dict)
    assert isinstance(summary["site_name"], str)
    assert isinstance(summary["short_description"], str)
    assert isinstance(summary["logo_preference"], str)
    assert isinstance(summary["style_words"], list)
    assert isinstance(summary["color_preferences"], list)
    assert isinstance(summary["font_preference"], str)
    assert isinstance(summary["seo_title"], str)
    assert isinstance(summary["seo_description"], str)
    assert isinstance(summary["missing_fields"], list)


def assert_summary_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "Orion site summary data must be an object"
    assert "summary" in data, "Orion site summary data must contain summary"

    summary = data["summary"]
    assert isinstance(summary, dict), "Orion site summary must be an object"
    assert_summary_contract(summary)
    return summary


def assert_proposal_contract(proposal: dict[str, Any]) -> None:
    missing = EXPECTED_PROPOSAL_KEYS - set(proposal.keys())
    assert not missing, f"Missing Orion site proposal keys: {missing}"

    assert isinstance(proposal["site_name"], str)
    assert proposal["site_name_font"] is None or isinstance(proposal["site_name_font"], str)
    assert proposal["logo_path"] is None or isinstance(proposal["logo_path"], str)
    assert proposal["primary_font"] is None or isinstance(proposal["primary_font"], str)
    assert proposal["theme"] is None or isinstance(proposal["theme"], dict)
    assert proposal["default_seo_title"] is None or isinstance(proposal["default_seo_title"], str)
    assert proposal["default_seo_description"] is None or isinstance(
        proposal["default_seo_description"],
        str,
    )
    assert isinstance(proposal["agent_notes"], str)
    assert isinstance(proposal["metadata"], dict)


def assert_proposal_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "Orion site proposal data must be an object"
    assert "proposal" in data, "Orion site proposal data must contain proposal"

    proposal = data["proposal"]
    assert isinstance(proposal, dict), "Orion site proposal must be an object"
    assert_proposal_contract(proposal)
    return proposal


def main() -> None:
    log("ORION SITE CAPABILITIES REQUIRE ADMIN SESSION")
    res = requests.get(
        f"{BASE}/api/orion/v1/site/capabilities",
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

    print("AGENT CHECK: Orion site capabilities endpoint rejects unauthenticated requests")

    session = login()

    log("ORION SITE CAPABILITIES RETURNS MINI CONTRACT")
    res = session.get(
        f"{BASE}/api/orion/v1/site/capabilities",
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(res, resource=ORION_RESOURCE, action="capabilities")
    capabilities = body["data"]["capabilities"]

    assert capabilities["task"] == "site_settings_setup"
    assert "summary_shape" in capabilities
    assert "proposal_shape" in capabilities
    assert "model_instruction" in capabilities
    assert capabilities["required_summary_fields"] == [
        "site_name",
        "short_description",
        "style_words",
        "color_preferences",
        "font_preference",
        "seo_description",
    ]

    print("AGENT CHECK: Orion site capabilities gives Mini Orion the response shapes")

    log("ORION SITE SUMMARY RETURNS AGENT ENVELOPE")
    message = (
        "The site name is Joyce Robins Gallery. It is a jewelry gallery "
        "and should feel clean and professional with black and white colors."
    )
    res = session.post(
        f"{BASE}/api/orion/v1/site/summary",
        json={"message": message},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="summarize")
    summary = assert_summary_data(body)

    assert summary["admin_message"] == message
    assert summary["model_status"] == "not_configured"
    assert summary["model_input"]["admin_message"] == message
    assert summary["model_input"]["capabilities"]["task"] == "site_settings_setup"
    assert summary["site_name"] == ""
    assert summary["short_description"] == ""
    assert summary["logo_preference"] == ""
    assert summary["style_words"] == []
    assert summary["color_preferences"] == []
    assert summary["font_preference"] == ""
    assert summary["seo_title"] == ""
    assert summary["seo_description"] == ""
    assert summary["missing_fields"] == [
        "site_name",
        "short_description",
        "style_words",
        "color_preferences",
        "font_preference",
        "seo_description",
    ]

    print("AGENT CHECK: Orion site summary uses ok/data/meta/error")
    print("AGENT CHECK: Orion site summary builds model_input without keyword detection")

    log("ORION SITE PROPOSAL RETURNS AGENT ENVELOPE")
    model_summary = dict(summary)
    model_summary.update(
        {
            "site_name": "Joyce Robins Gallery",
            "short_description": "Jewelry gallery and portfolio.",
            "logo_preference": "later",
            "style_words": ["clean", "professional"],
            "color_preferences": ["black", "white"],
            "font_preference": "sans-serif",
            "seo_title": "Joyce Robins Gallery",
            "seo_description": "Joyce Robins Gallery is a jewelry gallery showcasing handcrafted work.",
            "missing_fields": [],
            "model_status": "mocked_for_test",
        }
    )
    res = session.post(
        f"{BASE}/api/orion/v1/site/proposal",
        json={"summary": model_summary},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="propose")
    proposal = assert_proposal_data(body)

    assert proposal["site_name"] == "Joyce Robins Gallery"
    assert proposal["primary_font"] == "Inter, system-ui, sans-serif"
    assert proposal["default_seo_title"] == "Joyce Robins Gallery"
    assert proposal["metadata"]["orion_summary"] == model_summary

    print("AGENT CHECK: Orion site proposal accepts model-shaped summary but is not saved")

    log("ORION SITE APPLY SAVES PROPOSAL")
    res = session.post(
        f"{BASE}/api/orion/v1/site/apply",
        json={"proposal": proposal},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="apply")
    saved = body["data"]
    assert isinstance(saved, dict), "saved site settings must be an object"

    assert saved["site_name"] == proposal["site_name"]
    assert saved["primary_font"] == proposal["primary_font"]
    assert saved["theme"] == proposal["theme"]
    assert saved["default_seo_title"] == proposal["default_seo_title"]
    assert saved["default_seo_description"] == proposal["default_seo_description"]

    print("AGENT CHECK: Orion site apply saves through admin.site contract")
    log("ORION SITE SUMMARY FLOW PASSED")


if __name__ == "__main__":
    main()
