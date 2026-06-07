from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log


# From backend, run:
# python3 -m tests.api.orion.site_profile.orion_site_profile_flow


STEPS = [
    "tests.api.orion.site_profile.00_get_context",
    "tests.api.orion.site_profile.01_post_decide",
    "tests.api.orion.site_profile.02_post_post_proposal",
    "tests.api.orion.site_profile.03_post_apply",
]



def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()



def main() -> None:
    for index, step in enumerate(STEPS, start=1):
        log(f"ORION SITE PROFILE FLOW {index}/{len(STEPS)}: {step.rsplit('.', 1)[-1]}")
        run_step(step)

    log("ORION SITE PROFILE CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
