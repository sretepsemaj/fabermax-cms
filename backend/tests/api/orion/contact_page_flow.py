from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_error,
    assert_api_page_data,
    assert_api_success,
    log,
    print_body,
)


# From backend, run:
# python3 -m tests.api.orion.contact_page_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

AUTH_RESOURCE = "admin.auth"
ORION_RESOURCE = "admin.orion.pages.contact"
PAGES_RESOURCE = "admin.pages"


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


def create_contact_page(session: requests.Session) -> dict[str, Any]:
    log("CREATE CONTACT PAGE FOR ORION APPLY")
    res = session.post(
        f"{BASE}/api/admin/v1/pages",
        json={
            "title": "Contact",
            "path": "/orion-contact-test",
            "template": "contact",
            "published": True,
            "show_in_nav": False,
            "content": {},
        },
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(
        res,
        resource=PAGES_RESOURCE,
        action="create",
        status_code=201,
    )
    return assert_api_page_data(body)


def assert_capabilities_contract(capabilities: dict[str, Any]) -> None:
    assert capabilities["task"] == "contact_page_content"
    assert isinstance(capabilities["goal"], str)
    assert capabilities["goal"]
    assert capabilities["template"] == "contact"
    assert "summary_shape" in capabilities
    assert "proposal_shape" in capabilities
    assert capabilities["layout_variants"] == ["left", "center", "right"]
    assert capabilities["required_blocks"] == ["contact_details"]
    assert capabilities["max_sections"] == 3
    assert isinstance(capabilities["model_instruction"], str)
    assert capabilities["model_instruction"]

    block_types = [block["type"] for block in capabilities["allowed_blocks"]]
    assert block_types == ["contact_intro", "contact_details", "contact_form"]


def main() -> None:
    log("ORION CONTACT CAPABILITIES REQUIRE ADMIN SESSION")
    res = requests.get(
        f"{BASE}/api/orion/v1/pages/contact/capabilities",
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

    print("AGENT CHECK: Orion contact capabilities endpoint rejects unauthenticated requests")

    session = login()
    page = create_contact_page(session)

    log("ORION CONTACT CAPABILITIES RETURNS ALLOWED BLOCK CONTRACT")
    res = session.get(
        f"{BASE}/api/orion/v1/pages/contact/capabilities",
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(res, resource=ORION_RESOURCE, action="capabilities")
    capabilities = body["data"]["capabilities"]
    assert_capabilities_contract(capabilities)

    print("AGENT CHECK: Orion contact capabilities gives Mini Orion a strict block menu")

    log("ORION CONTACT SUMMARY BUILDS MODEL INPUT WITHOUT MODEL CALL")
    message = (
        "Build a clean centered contact page for Joyce Robins Gallery. "
        "Use hello@example.com, Santa Fe NM, and a simple contact form."
    )
    res = session.post(
        f"{BASE}/api/orion/v1/pages/contact/summary",
        json={
            "message": message,
            "page_id": page["id"],
            "current_content": page["content"],
        },
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(res, resource=ORION_RESOURCE, action="summarize")
    summary = body["data"]["summary"]

    assert summary["template"] == "contact"
    assert summary["admin_message"] == message
    assert summary["page_id"] == page["id"]
    assert summary["model_status"] == "not_configured"
    assert summary["model_input"]["task"] == "contact_page_content"
    assert summary["model_input"]["goal"] == capabilities["goal"]
    assert summary["model_input"]["admin_message"] == message
    assert summary["model_input"]["capabilities"]["template"] == "contact"
    assert summary["model_input"]["capabilities"]["proposal_shape"] == capabilities["proposal_shape"]

    print("AGENT CHECK: Orion contact summary is ready for a future model extractor")

    log("ORION CONTACT PROPOSAL ACCEPTS MODEL-SHAPED CONTENT")
    proposed_content = {
        "show_page_header": True,
        "page_header": {
            "eyebrow": "Contact",
            "heading": "Get in touch",
            "intro": "Reach out about available work, custom pieces, or gallery questions.",
        },
        "sections": [
            {
                "type": "contact_intro",
                "layout_variant": "center",
                "heading": "Let's connect",
                "body": "Send a note about available jewelry, custom work, or studio visits.",
            },
            {
                "type": "contact_details",
                "layout_variant": "center",
                "email": "hello@example.com",
                "phone": "",
                "location": "Santa Fe, NM",
            },
            {
                "type": "contact_form",
                "layout_variant": "center",
                "heading": "Send a message",
                "body": "Share a few details and I will get back to you soon.",
                "submit_label": "Send message",
            },
        ],
    }
    res = session.post(
        f"{BASE}/api/orion/v1/pages/contact/proposal",
        json={"summary": summary, "content": proposed_content},
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(res, resource=ORION_RESOURCE, action="propose")
    proposal = body["data"]["proposal"]

    assert proposal["template"] == "contact"
    assert proposal["content"] == proposed_content
    assert proposal["metadata"]["orion_summary"] == summary
    assert proposal["metadata"]["model_status"] == "not_configured"

    print("AGENT CHECK: Orion contact proposal carries model-shaped content but does not save")

    log("ORION CONTACT APPLY SAVES TO CONTACT PAGE CONTENT")
    res = session.post(
        f"{BASE}/api/orion/v1/pages/contact/apply",
        json={"page_id": page["id"], "proposal": proposal},
        timeout=TIMEOUT,
    )
    print_body(res)
    body = assert_api_success(res, resource=ORION_RESOURCE, action="apply")
    saved = assert_api_page_data(body)

    assert saved["id"] == page["id"]
    assert saved["template"] == "contact"
    assert saved["content"] == proposed_content

    print("AGENT CHECK: Orion contact apply saves only after explicit apply")
    log("ORION CONTACT PAGE FLOW PASSED")


if __name__ == "__main__":
    main()
