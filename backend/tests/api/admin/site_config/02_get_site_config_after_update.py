from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_config.site_config_contract import (
    assert_site_config_data,
    assert_site_config_matches_payload,
)
from tests.api.admin.site_config.site_config_state import read_site_config_state


# From backend, run:
# python3 -m tests.api.admin.site_config.02_get_site_config_after_update

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_config"


def main() -> None:
    state = read_site_config_state()
    assert state is not None, (
        "No site config state found. Run this first:\n"
        "python3 -m tests.api.admin.site_config.00_get_site_config"
    )
    assert "expected_updated_config" in state, (
        "No expected updated site config found. Run this first:\n"
        "python3 -m tests.api.admin.site_config.01_post_update_site_config"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET SITE CONFIG AFTER UPDATE")
    res = session.get(f"{BASE}/api/admin/v2/site-config", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    site_config = assert_site_config_data(body)
    assert_site_config_matches_payload(site_config, state["expected_updated_config"])

    print("AGENT CHECK: admin get reflects updated site config values")
    log("ADMIN SITE CONFIG GET AFTER UPDATE PASSED")


if __name__ == "__main__":
    main()
