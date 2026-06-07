from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.site_profile import test_get_site_profile


# From backend, run:
# python3 -m tests.api.public.site_profile.site_profile_public_flow


def main() -> None:
    log("PUBLIC SITE PROFILE FLOW 1/1: GET")
    test_get_site_profile.main()

    log("PUBLIC SITE PROFILE FLOW PASSED")


if __name__ == "__main__":
    main()
