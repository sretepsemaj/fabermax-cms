from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.cms_pages import test_get_page, test_list_pages


# Requires admin/cms_pages/00_post_create_pages.py and 03_patch_update_page.py first.
# From backend, run:
# python3 -m tests.api.public.cms_pages.cms_pages_public_flow


def main() -> None:
    log("PUBLIC CMS PAGES FLOW 1/2: LIST")
    test_list_pages.main()

    log("PUBLIC CMS PAGES FLOW 2/2: GET BY PATH")
    test_get_page.main()

    log("PUBLIC CMS PAGES FLOW PASSED")


if __name__ == "__main__":
    main()
