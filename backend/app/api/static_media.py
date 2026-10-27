from __future__ import annotations

import os
from collections.abc import Callable

from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from app.services.media._storage import SITES_DIR_NAME

# Before media moved into per-site folders it was stored at
# <media>/images/..., and those URLs may still be linked from outside. They
# belonged to the installation's original site (site 1).
LEGACY_TOP_LEVEL_DIRS = frozenset({"images"})


class SiteMediaFiles(StaticFiles):
    """Serves site media; old <prefix>/images/... URLs map to the original site's folder.

    Every file lives in a site's folder, sites/<public id>/..., and is served
    only when `may_view(public_id, session_cookie)` allows it. Anything else,
    or a file the request may not see, is the same 404 as a missing file.
    """

    def __init__(
        self,
        *,
        directory: str,
        legacy_site_public_id: Callable[[], str | None],
        may_view: Callable[[str, str], bool],
        session_cookie_name: Callable[[], str],
    ) -> None:
        super().__init__(directory=directory)
        self._legacy_site_public_id = legacy_site_public_id
        self._may_view = may_view
        self._session_cookie_name = session_cookie_name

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
        cookie = Request(scope).cookies.get(self._session_cookie_name()) or ""
        # The check reads the database, which blocks; keep it off the event loop.
        if not await run_in_threadpool(self._may_view, parts[1], cookie):
            raise HTTPException(status_code=404)
        response = await super().get_response(path, scope)
        # Answers depend on who asks; shared caches must not keep them.
        response.headers["Cache-Control"] = "private, no-cache"
        return response
