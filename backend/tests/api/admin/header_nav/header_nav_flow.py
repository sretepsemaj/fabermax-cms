from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log
from tests.api.public.header_nav import header_nav_public_flow


# From backend, run:
# python3 -m tests.api.admin.header_nav.header_nav_flow


ADMIN_STEPS = [
    "tests.api.admin.header_nav.00_get_header_nav",
    "tests.api.admin.header_nav.01_put_update_header_nav",
    "tests.api.admin.header_nav.02_get_header_nav_after_update",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("HEADER NAV FLOW 1/5: ADMIN GET ORIGINAL")
    run_step(ADMIN_STEPS[0])

    log("HEADER NAV FLOW 2/5: ADMIN PUT UPDATE")
    run_step(ADMIN_STEPS[1])

    log("HEADER NAV FLOW 3/5: ADMIN GET AFTER UPDATE")
    run_step(ADMIN_STEPS[2])

    log("HEADER NAV FLOW 4/5: PUBLIC GET")
    header_nav_public_flow.main()

    log("HEADER NAV FLOW 5/5: ADMIN RESTORE ORIGINAL")
    run_step("tests.api.admin.header_nav.03_restore_header_nav")

    log("HEADER NAV FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
