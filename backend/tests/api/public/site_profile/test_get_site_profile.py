from __future__ import annotations

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.site_profile.site_profile_contract import (
    assert_site_profile_matches_payload,
)
from tests.api.admin.site_profile.site_profile_state import read_site_profile_state
from tests.api.public.site_profile.contract import assert_site_profile_contract

# From backend, run:
# python3 -m tests.api.public.site_profile.test_get_site_profile

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.site_profile"



def main() -> None:
    state = read_site_profile_state()
    if state is not None and "expected_updated_profile" in state:
        expected_updated_profile = state["expected_updated_profile"]
    else:
        expected_updated_profile = None

    log("PUBLIC GET SITE PROFILE")
    res = requests.get(f"{BASE}/api/public/v1/site-profile", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    site_profile = body["data"]
    assert isinstance(site_profile, dict), "public site profile response data must be an object"
    assert_site_profile_contract(site_profile)

    if expected_updated_profile is not None:
        assert_site_profile_matches_payload(site_profile, expected_updated_profile)
        print("AGENT CHECK: public site profile reflects the admin update")

    print("AGENT CHECK: public site profile get uses ok/data/meta/error")
    print("AGENT CHECK: public site profile response shape is stable")
    log("PUBLIC SITE PROFILE GET PASSED")


if __name__ == "__main__":
    main()
