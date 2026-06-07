from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.orion.site_profile.orion_site_profile_contract import (
    assert_orion_site_profile_proposal_contract,
    assert_orion_site_profile_summary_contract,
)
from tests.api.orion.site_profile.orion_site_profile_state import (
    MEDIA_MESSAGE,
    SITE_TYPE_MESSAGE,
    STARTER_PAGES_MESSAGE,
    STATE_PATH,
    write_orion_site_profile_state,
)
from tests.api.admin.site_profile.site_profile_contract import assert_site_profile_data


# From backend, run:
# python3 -m tests.api.orion.site_profile.02_post_post_proposal

BASE = get_base_url()
TIMEOUT = 10
ORION_RESOURCE = "admin.orion.site_profile"
ADMIN_RESOURCE = "admin.site_profile"



def get_admin_site_profile(session) -> dict[str, object]:
    res = session.get(f"{BASE}/api/admin/v1/site-profile", timeout=TIMEOUT)
    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    return assert_site_profile_data(body)



def post_proposal(session, *, message: str, card_key: str, current_summary: dict[str, object] | None) -> tuple[dict[str, object], dict[str, object]]:
    payload = {
        "message": message,
        "current_summary": current_summary,
        "card_key": card_key,
        "current_card_draft": None,
    }
    res = session.post(f"{BASE}/api/orion/v1/site-profile/post-proposal", json=payload, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="propose")
    data = body["data"]
    assert isinstance(data, dict), "orion site profile post-proposal response data must be an object"

    summary = data["summary"]
    proposal = data["proposal"]
    assert isinstance(summary, dict), "orion site profile summary must be an object"
    assert isinstance(proposal, dict), "orion site profile proposal must be an object"
    assert_orion_site_profile_summary_contract(summary)
    assert_orion_site_profile_proposal_contract(proposal)
    return summary, proposal



def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)
    original_profile = get_admin_site_profile(session)

    log("ORION POST SITE PROFILE PROPOSAL: SITE TYPE")
    summary_1, proposal_1 = post_proposal(
        session,
        message=SITE_TYPE_MESSAGE,
        card_key="site_type",
        current_summary=None,
    )
    assert summary_1["admin_message"] == SITE_TYPE_MESSAGE
    assert proposal_1["profile_key"], "proposal.profile_key must not be empty"

    log("ORION POST SITE PROFILE PROPOSAL: STARTER PAGES")
    summary_2, proposal_2 = post_proposal(
        session,
        message=STARTER_PAGES_MESSAGE,
        card_key="starter_pages",
        current_summary=summary_1,
    )
    if summary_2["model_status"] != "disabled":
        assert summary_2["suggested_default_pages"], "starter pages summary should not be empty"
        assert proposal_2["default_pages"], "proposal.default_pages should not be empty"

    log("ORION POST SITE PROFILE PROPOSAL: MEDIA")
    summary_3, proposal_3 = post_proposal(
        session,
        message=MEDIA_MESSAGE,
        card_key="media",
        current_summary=summary_2,
    )
    if summary_3["model_status"] != "disabled":
        assert summary_3["suggested_media_roles"] or summary_3["suggested_collections"], (
            "media summary should include suggested roles or collections"
        )

    after_profile = get_admin_site_profile(session)
    assert after_profile == original_profile, (
        "post-proposal must not persist site profile changes before apply"
    )

    write_orion_site_profile_state(
        {
            "original_profile": original_profile,
            "final_summary": summary_3,
            "final_proposal": proposal_3,
        }
    )

    print("AGENT CHECK: post-proposal returns summary and proposal shapes")
    print("AGENT CHECK: no site profile persistence occurs before apply")
    print(f"AGENT CHECK: wrote Orion site profile state to {STATE_PATH}")
    log("ORION SITE PROFILE POST-PROPOSAL PASSED")


if __name__ == "__main__":
    main()
