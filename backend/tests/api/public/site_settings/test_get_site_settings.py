from __future__ import annotations

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.site_settings.site_settings_state import read_site_settings_state
from tests.api.public.site_settings.contract import assert_site_settings_contract


# Requires admin/site_settings/01_post_update_site_settings.py first.
# From backend, run:
# python3 -m tests.api.public.site_settings.test_get_site_settings

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.site"


def main() -> None:
    state = read_site_settings_state()
    assert state is not None, (
        "No site settings state found. Run this first:\n"
        "python3 -m tests.api.admin.site_settings.00_get_site_settings"
    )
    assert "expected_updated_settings" in state, (
        "No expected updated site settings found. Run this first:\n"
        "python3 -m tests.api.admin.site_settings.01_post_update_site_settings"
    )

    log("PUBLIC GET SITE SETTINGS")
    res = requests.get(f"{BASE}/api/public/v1/site", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    site_settings = body["data"]
    assert isinstance(site_settings, dict), "public site settings response data must be an object"
    assert_site_settings_contract(site_settings)

    for key, expected_value in state["expected_updated_settings"].items():
        assert site_settings[key] == expected_value, f"Expected public {key} to reflect admin update"

    print("AGENT CHECK: public site settings get uses ok/data/meta/error")
    print("AGENT CHECK: public site settings reflect the admin update")
    log("PUBLIC SITE SETTINGS GET PASSED")


if __name__ == "__main__":
    main()
