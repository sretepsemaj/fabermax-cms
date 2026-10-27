from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_config.site_config_contract import assert_site_config_data
from tests.api.admin.site_config.site_config_state import (
    STATE_PATH,
    write_site_config_state,
)

# From backend, run:
# python3 -m tests.api.admin.site_config.00_get_site_config

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_config"


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET SITE CONFIG")
    res = session.get(f"{BASE}/api/admin/v1/site-config", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    original_config = assert_site_config_data(body)

    write_site_config_state({"original_config": original_config})

    print("AGENT CHECK: admin site config get uses ok/data/meta/error")
    print(f"AGENT CHECK: wrote original site config state to {STATE_PATH}")
    log("ADMIN SITE CONFIG GET PASSED")


if __name__ == "__main__":
    main()
