from __future__ import annotations

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.site_config.site_config_contract import (
    assert_site_config_matches_payload,
)
from tests.api.admin.site_config.site_config_state import read_site_config_state
from tests.api.public.site_config.contract import assert_site_config_contract

# Requires admin/site_config/01_post_update_site_config.py first.
# From backend, run:
# python3 -m tests.api.public.site_config.test_get_site_config

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.site_config"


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

    log("PUBLIC GET SITE CONFIG")
    res = requests.get(f"{BASE}/api/public/v1/site-config", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    site_config = body["data"]
    assert isinstance(site_config, dict), "public site config response data must be an object"
    assert_site_config_contract(site_config)
    assert_site_config_matches_payload(site_config, state["expected_updated_config"])

    print("AGENT CHECK: public site config get uses ok/data/meta/error")
    print("AGENT CHECK: public site config reflects the admin update")
    log("PUBLIC SITE CONFIG GET PASSED")


if __name__ == "__main__":
    main()
