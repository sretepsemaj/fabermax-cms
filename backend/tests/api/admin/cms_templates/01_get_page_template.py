from __future__ import annotations

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.cms_templates.cms_templates_contract import (
    assert_page_template_contract,
    assert_page_template_data,
)


# From backend, run:
# python3 -m tests.api.admin.cms_templates.01_get_page_template

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.page_templates"


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET LIST PAGE TEMPLATES TO CHOOSE REAL TEMPLATE")
    res = session.get(f"{BASE}/api/admin/v1/page-templates", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="list")
    templates = assert_api_list_data(body)
    assert templates, "Expected at least one page template"

    first_template = templates[0]
    assert_page_template_contract(first_template)
    template_key = first_template["value"]

    log(f"ADMIN GET PAGE TEMPLATE {template_key}")
    res = session.get(f"{BASE}/api/admin/v1/page-templates/{template_key}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    template = assert_page_template_data(body)
    assert template["value"] == template_key
    assert template["label"] == first_template["label"]

    print("AGENT CHECK: page template get uses data.template")
    print("AGENT CHECK: admin page template get returns the requested real template")
    log("ADMIN PAGE TEMPLATE GET PASSED")


if __name__ == "__main__":
    main()
