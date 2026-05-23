from __future__ import annotations

from tests.api.admin.cms_pages.admin import test_cms_pages_cru
from tests.api.admin.cms_pages.admin import test_cms_pages_d
from tests.api.admin.cms_pages.public import test_cms_pages
from tests.api._helpers import log


# From backend, run:
# python3 -m tests.api.cms_pages.cms_pages_flow


def main() -> None:
    log("CMS PAGES FLOW 1/3: ADMIN CREATE READ UPDATE")
    test_cms_pages_cru.main()

    log("CMS PAGES FLOW 2/3: PUBLIC CONTRACT AND VISIBILITY")
    test_cms_pages.main()

    log("CMS PAGES FLOW 3/3: ADMIN DELETE")
    test_cms_pages_d.main()

    log("CMS PAGES FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
