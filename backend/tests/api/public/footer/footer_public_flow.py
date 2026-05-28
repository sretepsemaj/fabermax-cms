from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.footer import test_get_footer


# Requires admin/footer/01_put_update_footer.py first.
# From backend, run:
# python3 -m tests.api.public.footer.footer_public_flow


def main() -> None:
    log("PUBLIC FOOTER FLOW 1/1: GET")
    test_get_footer.main()

    log("PUBLIC FOOTER FLOW PASSED")


if __name__ == "__main__":
    main()
