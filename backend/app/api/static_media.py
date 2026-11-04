from __future__ import annotations

import logging
import os
from collections.abc import Callable, Mapping
from pathlib import Path

from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from app.services.media._storage import SITES_DIR_NAME
from app.services.media.images.sizes import SIZES_DIR, ensure_size

# Before media moved into per-site folders it was stored at
# <media>/images/..., and those URLs may still be linked from outside. They
# belonged to the installation's original site (site 1).
LEGACY_TOP_LEVEL_DIRS = frozenset({"images"})

logger = logging.getLogger(__name__)


class SiteMediaFiles(StaticFiles):
    """Serves site media; old <prefix>/images/... URLs map to the original site's folder.

    Every file lives in a site's folder, sites/<public id>/..., and is served
    only when `may_view(public_id, cookies)` allows it: the login cookie, or a demo link's. Anything else,
    or a file the request may not see, is the same 404 as a missing file.

    A picture's smaller size (.../sizes/<key>-<width>.webp) that is not made yet
    is made from its main file on first request, so pictures saved before sizes
    existed work too.
    """

    def __init__(
        self,
        *,
        directory: str,
        legacy_site_public_id: Callable[[], str | None],
        may_view: Callable[[str, Mapping[str, str]], bool],
    ) -> None:
        super().__init__(directory=directory)
        self._legacy_site_public_id = legacy_site_public_id
        self._may_view = may_view

    def get_path(self, scope: Scope) -> str:
        path = super().get_path(scope)
        if path.split(os.sep, 1)[0] in LEGACY_TOP_LEVEL_DIRS:
            public_id = self._legacy_site_public_id()
            if public_id:
                return os.path.join(SITES_DIR_NAME, public_id, path)
        return path

    async def get_response(self, path: str, scope: Scope) -> Response:
        parts = path.split(os.sep)
        if len(parts) < 3 or parts[0] != SITES_DIR_NAME or not parts[1]:
            raise HTTPException(status_code=404)
        cookies = Request(scope).cookies
        # The check reads the database, which blocks; keep it off the event loop.
        if not await run_in_threadpool(self._may_view, parts[1], cookies):
            raise HTTPException(status_code=404)
        if parts[-2] == SIZES_DIR and self.directory is not None:
            await run_in_threadpool(self._make_size, path)
        response = await super().get_response(path, scope)
        # Answers depend on who asks; shared caches must not keep them.
        response.headers["Cache-Control"] = "private, no-cache"
        return response

    def _make_size(self, path: str) -> None:
        root = Path(str(self.directory)).resolve()
        full = (root / path).resolve()
        if not full.is_relative_to(root):
            return
        try:
            ensure_size(full)
        except Exception:
            # A main file that cannot be read stays a plain 404 for its sizes.
            logger.exception("A picture size could not be made: %s", path)
