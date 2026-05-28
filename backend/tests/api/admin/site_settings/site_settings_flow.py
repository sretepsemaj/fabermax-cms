from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log
from tests.api.public.site_settings import site_settings_public_flow


# From backend, run:
# python3 -m tests.api.admin.site_settings.site_settings_flow


ADMIN_STEPS = [
    "tests.api.admin.site_settings.00_get_site_settings",
    "tests.api.admin.site_settings.01_post_update_site_settings",
    "tests.api.admin.site_settings.02_get_site_settings_after_update",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("SITE SETTINGS FLOW 1/5: ADMIN GET ORIGINAL")
    run_step(ADMIN_STEPS[0])

    log("SITE SETTINGS FLOW 2/5: ADMIN POST UPDATE")
    run_step(ADMIN_STEPS[1])

    log("SITE SETTINGS FLOW 3/5: ADMIN GET AFTER UPDATE")
    run_step(ADMIN_STEPS[2])

    log("SITE SETTINGS FLOW 4/5: PUBLIC GET")
    site_settings_public_flow.main()

    log("SITE SETTINGS FLOW 5/5: ADMIN RESTORE ORIGINAL")
    run_step("tests.api.admin.site_settings.03_restore_site_settings")

    log("SITE SETTINGS FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
