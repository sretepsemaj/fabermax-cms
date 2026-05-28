from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.header_nav import test_get_header_nav


# Requires admin/header_nav/01_put_update_header_nav.py first.
# From backend, run:
# python3 -m tests.api.public.header_nav.header_nav_public_flow


def main() -> None:
    log("PUBLIC HEADER NAV FLOW 1/1: GET")
    test_get_header_nav.main()

    log("PUBLIC HEADER NAV FLOW PASSED")


if __name__ == "__main__":
    main()
