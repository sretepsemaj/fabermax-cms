from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_error,
    assert_api_list_data,
    assert_api_success,
    log,
    print_body,
)


# From backend, run:
# python3 -m tests.api.admin.test_page_templates

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10
RESOURCE = "admin.page_templates"

EXPECTED_TEMPLATE_KEYS = {
    "value",
    "label",
    "description",
    "structured_fields",
}


def assert_template_contract(template: dict[str, Any]) -> None:
    missing = EXPECTED_TEMPLATE_KEYS - set(template.keys())
    assert not missing, f"Missing template keys: {missing}"

    assert isinstance(template["value"], str)
    assert isinstance(template["label"], str)
    assert template["description"] is None or isinstance(template["description"], str)
    assert isinstance(template["structured_fields"], list)

    for field in template["structured_fields"]:
        assert isinstance(field, dict), "structured_fields entries must be objects"
        assert isinstance(field["name"], str)
        assert isinstance(field["label"], str)
        assert field["input"] in {"text", "textarea", "email", "select"}


def assert_template_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "template response data must be an object"
    assert "template" in data, "template response data must contain template"

    template = data["template"]
    assert isinstance(template, dict), "data.template must be an object"
    return template


def login() -> requests.Session:
    session = requests.Session()

    log("ADMIN LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": "admin", "password": "password"},
        timeout=TIMEOUT,
    )
    print_body(res)
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"

    return session


def main() -> None:
    session = login()

    log("ADMIN PAGE TEMPLATE LIST RETURNS AGENT ENVELOPE")
    res = session.get(f"{BASE}/api/admin/page-templates", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    templates = assert_api_list_data(body)
    assert templates, "Expected at least one page template"

    for template in templates:
        assert_template_contract(template)

    print("AGENT CHECK: template list uses data.items and meta.count")

    first_template = templates[0]

    log("ADMIN PAGE TEMPLATE GET RETURNS DATA.TEMPLATE")
    res = session.get(
        f"{BASE}/api/admin/page-templates/{first_template['value']}",
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    template = assert_template_data(body)
    assert_template_contract(template)
    assert template["value"] == first_template["value"]

    print("AGENT CHECK: single template response uses data.template")

    log("ADMIN PAGE TEMPLATE MISSING RETURNS AGENT ERROR")
    res = session.get(
        f"{BASE}/api/admin/page-templates/missing-agent-template",
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="get",
        code="ADMIN_PAGE_TEMPLATE_NOT_FOUND",
        status_code=404,
    )

    print("AGENT CHECK: missing template response has no FastAPI detail wrapper")
    log("ADMIN PAGE TEMPLATES AGENT CONTRACT PASSED")


if __name__ == "__main__":
    main()

