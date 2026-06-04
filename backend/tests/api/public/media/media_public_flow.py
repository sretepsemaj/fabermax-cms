from __future__ import annotations

from tests.api._helpers import log
from tests.api.public.media import test_get_featured_images, test_get_list_images


# From backend, run:
# python3 -m tests.api.public.media.media_public_flow


def main() -> None:
    log("PUBLIC MEDIA FLOW 1/2: LIST")
    test_get_list_images.main()

    log("PUBLIC MEDIA FLOW 2/2: FEATURED")
    test_get_featured_images.main()

    log("PUBLIC MEDIA FLOW PASSED")


if __name__ == "__main__":
    main()
