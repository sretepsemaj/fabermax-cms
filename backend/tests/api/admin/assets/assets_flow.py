from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log
from tests.api.public.assets import assets_public_flow


# From backend, run:
# python3 -m tests.api.admin.assets.assets_flow


ADMIN_STEPS = [
    "tests.api.admin.assets.00_post_upload_image",
    "tests.api.admin.assets.01_get_list_images",
    "tests.api.admin.assets.02_get_image",
    "tests.api.admin.assets.03_post_update_image",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("ASSETS FLOW 1/6: ADMIN POST UPLOAD")
    run_step(ADMIN_STEPS[0])

    log("ASSETS FLOW 2/6: ADMIN GET LIST")
    run_step(ADMIN_STEPS[1])

    log("ASSETS FLOW 3/6: ADMIN GET IMAGE")
    run_step(ADMIN_STEPS[2])

    log("ASSETS FLOW 4/6: ADMIN POST UPDATE")
    run_step(ADMIN_STEPS[3])

    log("ASSETS FLOW 5/6: PUBLIC CONTRACT")
    assets_public_flow.main()

    log("ASSETS FLOW 6/6: ADMIN DELETE")
    run_step("tests.api.admin.assets.04_delete_image")

    log("ASSETS FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
