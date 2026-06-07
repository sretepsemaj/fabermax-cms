from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log
from tests.api.public.site_profile import site_profile_public_flow


# From backend, run:
# python3 -m tests.api.admin.site_profile.site_profile_flow


ADMIN_STEPS = [
    "tests.api.admin.site_profile.00_get_site_profile",
    "tests.api.admin.site_profile.01_post_update_site_profile",
    "tests.api.admin.site_profile.02_get_site_profile_after_update",
]



def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()



def main() -> None:
    log("SITE PROFILE FLOW 1/5: ADMIN GET ORIGINAL")
    run_step(ADMIN_STEPS[0])

    log("SITE PROFILE FLOW 2/5: ADMIN POST UPDATE")
    run_step(ADMIN_STEPS[1])

    log("SITE PROFILE FLOW 3/5: ADMIN GET AFTER UPDATE")
    run_step(ADMIN_STEPS[2])

    log("SITE PROFILE FLOW 4/5: PUBLIC GET")
    site_profile_public_flow.main()

    log("SITE PROFILE FLOW 5/5: ADMIN RESTORE ORIGINAL")
    run_step("tests.api.admin.site_profile.03_restore_site_profile")

    log("SITE PROFILE FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
