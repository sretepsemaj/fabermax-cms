from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.site_config import test_get_site_config


# Requires admin/site_config/01_post_update_site_config.py first.
# From backend, run:
# python3 -m tests.api.public.site_config.site_config_public_flow


def main() -> None:
    log("PUBLIC SITE CONFIG FLOW 1/1: GET")
    test_get_site_config.main()

    log("PUBLIC SITE CONFIG FLOW PASSED")


if __name__ == "__main__":
    main()
