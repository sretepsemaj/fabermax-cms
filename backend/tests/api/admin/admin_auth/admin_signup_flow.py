from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log

# From backend, run:
# python3 -m tests.api.admin.admin_auth.admin_signup_flow

STEPS = [
    "tests.api.admin.admin_auth.05_post_signup",
    "tests.api.admin.admin_auth.06_get_me_after_signup",
    "tests.api.admin.admin_auth.07_post_signup_bad_invite",
    "tests.api.admin.admin_auth.08_post_signup_duplicate_account",
    "tests.api.admin.admin_auth.09_post_signup_weak_password",
    "tests.api.admin.admin_auth.10_post_signup_email_mismatch",
    "tests.api.admin.admin_auth.11_post_signup_accepted_invite_reuse",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    total = len(STEPS)
    for index, step in enumerate(STEPS, start=1):
        label = step.rsplit(".", 1)[-1].replace("_", " ").upper()
        log(f"ADMIN SIGNUP FLOW {index}/{total}: {label}")
        run_step(step)

    log("ADMIN SIGNUP FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
