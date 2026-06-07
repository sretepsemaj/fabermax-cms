from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.orion.site_profile.orion_site_profile_contract import (
    assert_orion_site_profile_context_contract,
)


# From backend, run:
# python3 -m tests.api.orion.site_profile.00_get_context

BASE = get_base_url()
TIMEOUT = 10
ORION_RESOURCE = "admin.orion.site_profile"



def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ORION GET SITE PROFILE CONTEXT")
    res = session.get(f"{BASE}/api/orion/v1/site-profile/context", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="context")
    data = body["data"]
    assert isinstance(data, dict), "orion site profile context response data must be an object"
    context = data["context"]
    assert isinstance(context, dict), "orion site profile context must be an object"
    assert_orion_site_profile_context_contract(context)

    print("AGENT CHECK: orion site profile context uses ok/data/meta/error")
    print("AGENT CHECK: orion site profile context exposes staged summary and proposal shapes")
    log("ORION SITE PROFILE CONTEXT PASSED")


if __name__ == "__main__":
    main()
