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
)

# From backend, run:
# python3 -m tests.api.admin.cms_templates.00_get_list_page_templates

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.page_templates"


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET LIST PAGE TEMPLATES")
    res = session.get(f"{BASE}/api/admin/v1/page-templates", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="list")
    templates = assert_api_list_data(body)
    assert templates, "Expected at least one page template"

    for template in templates:
        assert_page_template_contract(template)

    print("AGENT CHECK: page templates list uses data.items and meta.count")
    print("AGENT CHECK: admin page templates list returns at least one contract-valid template")
    log("ADMIN PAGE TEMPLATES LIST PASSED")


if __name__ == "__main__":
    main()
