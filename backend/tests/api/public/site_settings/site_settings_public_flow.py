from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.site_settings import test_get_site_settings


# Requires admin/site_settings/01_post_update_site_settings.py first.
# From backend, run:
# python3 -m tests.api.public.site_settings.site_settings_public_flow


def main() -> None:
    log("PUBLIC SITE SETTINGS FLOW 1/1: GET")
    test_get_site_settings.main()

    log("PUBLIC SITE SETTINGS FLOW PASSED")


if __name__ == "__main__":
    main()
