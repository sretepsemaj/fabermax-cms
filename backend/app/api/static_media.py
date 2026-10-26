from __future__ import annotations

import os
from collections.abc import Callable

from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from app.services.media._storage import SITES_DIR_NAME

# Before media moved into per-site folders it was stored at
# <media>/images/..., and those URLs may still be linked from outside. They
# belonged to the installation's original site (site 1).
LEGACY_TOP_LEVEL_DIRS = frozenset({"images"})


class SiteMediaFiles(StaticFiles):
    """Serves site media; old <prefix>/images/... URLs map to the original site's folder."""

    def __init__(self, *, directory: str, legacy_site_public_id: Callable[[], str | None]) -> None:
        super().__init__(directory=directory)
        self._legacy_site_public_id = legacy_site_public_id

    def get_path(self, scope: Scope) -> str:
        path = super().get_path(scope)
        if path.split(os.sep, 1)[0] in LEGACY_TOP_LEVEL_DIRS:
            public_id = self._legacy_site_public_id()
            if public_id:
                return os.path.join(SITES_DIR_NAME, public_id, path)
        return path
