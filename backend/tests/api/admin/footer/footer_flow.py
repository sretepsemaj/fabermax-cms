from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log
from tests.api.public.footer import footer_public_flow


# From backend, run:
# python3 -m tests.api.admin.footer.footer_flow


ADMIN_STEPS = [
    "tests.api.admin.footer.00_get_footer",
    "tests.api.admin.footer.01_put_update_footer",
    "tests.api.admin.footer.02_get_footer_after_update",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("FOOTER FLOW 1/5: ADMIN GET ORIGINAL")
    run_step(ADMIN_STEPS[0])

    log("FOOTER FLOW 2/5: ADMIN PUT UPDATE")
    run_step(ADMIN_STEPS[1])

    log("FOOTER FLOW 3/5: ADMIN GET AFTER UPDATE")
    run_step(ADMIN_STEPS[2])

    log("FOOTER FLOW 4/5: PUBLIC GET")
    footer_public_flow.main()

    log("FOOTER FLOW 5/5: ADMIN RESTORE ORIGINAL")
    run_step("tests.api.admin.footer.03_restore_footer")

    log("FOOTER FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
