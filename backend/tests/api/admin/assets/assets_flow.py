from __future__ import annotations

from tests.api._helpers import log
from tests.api.admin.assets.admin import test_assets_cru
from tests.api.admin.assets.admin import test_assets_d
from tests.api.admin.assets.public import test_assets


# From backend, run:
# python3 -m tests.api.assets.assets_flow


def main() -> None:
    log("ASSETS FLOW 1/3: ADMIN CREATE READ UPDATE")
    test_assets_cru.main()

    log("ASSETS FLOW 2/3: PUBLIC CONTRACT AND VISIBILITY")
    test_assets.main()

    log("ASSETS FLOW 3/3: ADMIN DELETE")
    test_assets_d.main()

    log("ASSETS FULL AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()

