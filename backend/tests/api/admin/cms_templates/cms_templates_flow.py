from __future__ import annotations

from importlib import import_module

from tests.api._helpers import log


# From backend, run:
# python3 -m tests.api.admin.cms_templates.cms_templates_flow


ADMIN_STEPS = [
    "tests.api.admin.cms_templates.00_get_list_page_templates",
    "tests.api.admin.cms_templates.01_get_page_template",
]


def run_step(module_name: str) -> None:
    module = import_module(module_name)
    module.main()


def main() -> None:
    log("CMS TEMPLATES FLOW 1/2: ADMIN GET LIST")
    run_step(ADMIN_STEPS[0])

    log("CMS TEMPLATES FLOW 2/2: ADMIN GET TEMPLATE")
    run_step(ADMIN_STEPS[1])

    log("CMS TEMPLATES FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
