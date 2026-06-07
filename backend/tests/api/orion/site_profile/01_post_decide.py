from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.orion.site_profile.orion_site_profile_contract import (
    assert_orion_site_profile_decide_contract,
)


# From backend, run:
# python3 -m tests.api.orion.site_profile.01_post_decide

BASE = get_base_url()
TIMEOUT = 10
ORION_RESOURCE = "admin.orion.site_profile"

UPDATE_CARD_PAYLOAD = {
    "message": "this is a services site for an electrician serving potential customers",
    "current_draft": None,
    "card_key": "site_type",
    "current_card_draft": None,
}

ANSWER_QUESTION_PAYLOAD = {
    "message": "what does this card do?",
    "current_draft": None,
    "card_key": "site_type",
    "current_card_draft": None,
}

SAVE_CARD_PAYLOAD = {
    "message": "save this card",
    "current_draft": None,
    "card_key": "site_type",
    "current_card_draft": None,
}



def assert_decide_case(session, payload: dict[str, object], allowed_modes: set[str]) -> None:
    res = session.post(f"{BASE}/api/orion/v1/site-profile/decide", json=payload, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ORION_RESOURCE, action="decide")
    data = body["data"]
    assert isinstance(data, dict), "orion site profile decide response data must be an object"
    decision = data["decision"]
    assert isinstance(decision, dict), "orion site profile decision must be an object"
    parsed = assert_orion_site_profile_decide_contract(decision)
    assert parsed["mode"] in allowed_modes, (
        f"Expected decide mode in {sorted(allowed_modes)}, got {parsed['mode']}"
    )



def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ORION POST SITE PROFILE DECIDE: UPDATE-LIKE TURN")
    assert_decide_case(session, UPDATE_CARD_PAYLOAD, {"update_card", "answer_question"})
    print("AGENT CHECK: decide response shape is stable for a site_type content turn")

    log("ORION POST SITE PROFILE DECIDE: ANSWER QUESTION")
    assert_decide_case(session, ANSWER_QUESTION_PAYLOAD, {"answer_question"})
    print("AGENT CHECK: decide can classify a card question turn")

    log("ORION POST SITE PROFILE DECIDE: SAVE CARD")
    assert_decide_case(session, SAVE_CARD_PAYLOAD, {"save_card", "answer_question"})
    print("AGENT CHECK: decide response shape is stable for a save-like turn")

    log("ORION SITE PROFILE DECIDE PASSED")


if __name__ == "__main__":
    main()
