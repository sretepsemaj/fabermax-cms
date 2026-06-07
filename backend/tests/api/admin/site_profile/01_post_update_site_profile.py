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
)
from tests.api.admin.site_profile.site_profile_state import (
    STATE_PATH,
    read_site_profile_state,
    write_site_profile_state,
)


# From backend, run:
# python3 -m tests.api.admin.site_profile.01_post_update_site_profile

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_profile"
TEST_UPDATE_PAYLOAD = {
    "profile_key": "electrician_services_site",
    "profile_version": "1",
    "label": "Electrician Services Site",
    "description": "Services site for an electrician serving potential customers.",
    "status": "active",
    "is_active": True,
    "media_vocabulary": {
        "roles": ["hero_image", "profile_image", "service_image", "project_image"],
        "collections": ["projects", "services"],
    },
    "localization": {
        "admin_locale": "en",
        "fallback_locale": "en",
        "enabled_locales": ["en"],
    },
    "enabled_templates": ["home", "content", "images", "contact"],
    "default_pages": [
        {"title": "Home", "path": "/", "template": "home"},
        {"title": "About", "path": "/about", "template": "content"},
        {"title": "Services", "path": "/services", "template": "content"},
        {"title": "Projects", "path": "/projects", "template": "content"},
        {"title": "Contact", "path": "/contact", "template": "contact"},
    ],
    "template_defaults": {
        "images": {
            "source": {"mode": "all", "media_role": "project_image"},
            "display": {"layout": "grid", "show_title": True},
        }
    },
    "setup_questions": [
        {
            "key": "collections",
            "question": "What kinds of projects or services should the site organize?",
            "examples": ["projects", "services"],
        }
    ],
    "agent_notes": "Agent test site profile update contract.",
    "metadata": {"test_case": "admin_site_profile_update"},
}



def main() -> None:
    state = read_site_profile_state()
    assert state is not None, (
        "No site profile state found. Run this first:\n"
        "python3 -m tests.api.admin.site_profile.00_get_site_profile"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST UPDATE SITE PROFILE")
    res = session.post(f"{BASE}/api/admin/v1/site-profile", json=TEST_UPDATE_PAYLOAD, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_profile = assert_site_profile_data(body)
    assert_site_profile_matches_payload(updated_profile, TEST_UPDATE_PAYLOAD)

    state["expected_updated_profile"] = TEST_UPDATE_PAYLOAD
    write_site_profile_state(state)

    print("AGENT CHECK: admin site profile update returns updated singleton values")
    print(f"AGENT CHECK: wrote expected updated site profile to {STATE_PATH}")
    log("ADMIN SITE PROFILE UPDATE PASSED")


if __name__ == "__main__":
    main()
