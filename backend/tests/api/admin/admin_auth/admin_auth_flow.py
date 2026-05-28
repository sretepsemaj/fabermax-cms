from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log


# From backend, run:
# python3 -m tests.api.admin.admin_auth.admin_auth_flow

STEPS = [
    "tests.api.admin.admin_auth.00_post_login",
    "tests.api.admin.admin_auth.01_get_me",
    "tests.api.admin.admin_auth.02_post_logout",
    "tests.api.admin.admin_auth.03_get_me_after_logout",
    "tests.api.admin.admin_auth.04_post_bad_login",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("ADMIN AUTH FLOW 1/5: POST LOGIN")
    run_step(STEPS[0])

    log("ADMIN AUTH FLOW 2/5: GET ME")
    run_step(STEPS[1])

    log("ADMIN AUTH FLOW 3/5: POST LOGOUT")
    run_step(STEPS[2])

    log("ADMIN AUTH FLOW 4/5: GET ME AFTER LOGOUT")
    run_step(STEPS[3])

    log("ADMIN AUTH FLOW 5/5: POST BAD LOGIN")
    run_step(STEPS[4])

    log("ADMIN AUTH FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
