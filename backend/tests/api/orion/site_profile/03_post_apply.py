from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_profile.site_profile_contract import (
    assert_site_profile_data,
    assert_site_profile_matches_payload,
    site_profile_update_payload,
)
from tests.api.orion.site_profile.orion_site_profile_contract import (
    assert_orion_site_profile_apply_contract,
)
from tests.api.orion.site_profile.orion_site_profile_state import (
    clear_orion_site_profile_state,
    read_orion_site_profile_state,
)

# From backend, run:
# python3 -m tests.api.orion.site_profile.03_post_apply

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_profile"
PUBLIC_RESOURCE = "public.site_profile"



def get_admin_site_profile(session) -> dict[str, object]:
    res = session.get(f"{BASE}/api/admin/v1/site-profile", timeout=TIMEOUT)
    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    return assert_site_profile_data(body)



def get_public_site_profile() -> dict[str, object]:
    import requests

    res = requests.get(f"{BASE}/api/public/v1/site-profile", timeout=TIMEOUT)
    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    data = body["data"]
    assert isinstance(data, dict), "public site profile response data must be an object"
    return data



def main() -> None:
    state = read_orion_site_profile_state()
    assert state is not None, (
        "No Orion site profile state found. Run this first:\n"
        "python3 -m tests.api.orion.site_profile.02_post_post_proposal"
    )
    assert "final_proposal" in state, "Orion site profile state is missing final_proposal"
    assert "original_profile" in state, "Orion site profile state is missing original_profile"

    session = login_admin(base=BASE, timeout=TIMEOUT)
    restore_payload = site_profile_update_payload(state["original_profile"])

    try:
        log("ADMIN SAVE REVIEWED SITE PROFILE PROPOSAL")
        current = get_admin_site_profile(session)
        payload = site_profile_update_payload(current)
        proposal = state["final_proposal"]
        for field in ("profile_key", "profile_version", "label", "description", "status", "is_active", "agent_notes"):
            payload[field] = proposal[field]
        current_metadata = current["metadata"]
        proposal_metadata = proposal["metadata"]
        assert isinstance(current_metadata, dict) and isinstance(proposal_metadata, dict)
        payload["metadata"] = {**current_metadata, **proposal_metadata}
        res = session.post(
            f"{BASE}/api/admin/v1/site-profile",
            json=payload,
            timeout=TIMEOUT,
        )
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
        applied_profile = body["data"]
        assert isinstance(applied_profile, dict), "admin save response data must be an object"
        assert_orion_site_profile_apply_contract(applied_profile)

        admin_profile = get_admin_site_profile(session)
        public_profile = get_public_site_profile()

        expected_profile_key = state["final_proposal"]["profile_key"]
        assert admin_profile["profile_key"] == expected_profile_key
        assert public_profile["profile_key"] == expected_profile_key
        assert admin_profile["media_vocabulary"] == current["media_vocabulary"]
        assert public_profile["media_vocabulary"] == current["media_vocabulary"]

        print("AGENT CHECK: normal admin save persists the reviewed site profile proposal")
        print("AGENT CHECK: admin and public site profile reflect the applied proposal")
    finally:
        log("ORION RESTORE ORIGINAL SITE PROFILE AFTER APPLY TEST")
        restore_res = session.post(f"{BASE}/api/admin/v1/site-profile", json=restore_payload, timeout=TIMEOUT)
        print_body(restore_res)
        restore_body = assert_api_success(restore_res, resource=ADMIN_RESOURCE, action="update")
        restored_profile = assert_site_profile_data(restore_body)
        assert_site_profile_matches_payload(restored_profile, restore_payload)
        clear_orion_site_profile_state()

    log("ADMIN SAVE OF ORION SITE PROFILE PROPOSAL PASSED")


if __name__ == "__main__":
    main()
