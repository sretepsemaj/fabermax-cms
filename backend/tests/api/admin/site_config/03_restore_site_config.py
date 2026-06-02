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
    site_config_update_payload,
)
from tests.api.admin.site_config.site_config_state import (
    clear_site_config_state,
    read_site_config_state,
)


# From backend, run:
# python3 -m tests.api.admin.site_config.03_restore_site_config

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_config"


def main() -> None:
    state = read_site_config_state()
    assert state is not None, (
        "No site config state found. Run this first:\n"
        "python3 -m tests.api.admin.site_config.00_get_site_config"
    )
    assert "original_config" in state, "Site config state is missing original_config"

    session = login_admin(base=BASE, timeout=TIMEOUT)
    restore_payload = site_config_update_payload(state["original_config"])

    try:
        log("ADMIN RESTORE ORIGINAL SITE CONFIG")
        res = session.put(f"{BASE}/api/admin/v2/site-config", json=restore_payload, timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
        restored_config = assert_site_config_data(body)
        assert_site_config_matches_payload(restored_config, restore_payload)

        print("AGENT CHECK: admin restore reapplies original singleton site config")
    finally:
        clear_site_config_state()

    log("ADMIN SITE CONFIG RESTORE PASSED")


if __name__ == "__main__":
    main()
