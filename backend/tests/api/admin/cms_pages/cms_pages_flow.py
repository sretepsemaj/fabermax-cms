from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log
from tests.api.public.cms_pages import cms_pages_public_flow


# From backend, run:
# python3 -m tests.api.admin.cms_pages.cms_pages_flow


ADMIN_STEPS = [
    "tests.api.admin.cms_pages.00_post_create_pages",
    "tests.api.admin.cms_pages.01_get_list_pages",
    "tests.api.admin.cms_pages.02_get_page",
    "tests.api.admin.cms_pages.03_patch_update_page",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("CMS PAGES FLOW 1/6: ADMIN POST CREATE")
    run_step(ADMIN_STEPS[0])

    log("CMS PAGES FLOW 2/6: ADMIN GET LIST")
    run_step(ADMIN_STEPS[1])

    log("CMS PAGES FLOW 3/6: ADMIN GET BY ID")
    run_step(ADMIN_STEPS[2])

    log("CMS PAGES FLOW 4/6: ADMIN PATCH UPDATE")
    run_step(ADMIN_STEPS[3])

    log("CMS PAGES FLOW 5/6: PUBLIC CONTRACT")
    cms_pages_public_flow.main()

    log("CMS PAGES FLOW 6/6: ADMIN DELETE")
    run_step("tests.api.admin.cms_pages.04_delete_pages")

    log("CMS PAGES FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
