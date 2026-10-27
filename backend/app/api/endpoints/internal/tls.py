from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.sites.hosts import is_served_address

# Called only by the web server in front of the app (ops/Caddyfile), before it
# requests an HTTPS certificate for an address. It lives outside /api, which
# the web server forwards from the internet; /internal is not forwarded.
router = APIRouter()


@router.get("/tls-allowed", include_in_schema=False)
def tls_allowed(domain: str = Query(""), db: Session = Depends(get_db)) -> dict[str, bool]:
    if not is_served_address(db, domain):
        raise HTTPException(status_code=404)
    return {"allowed": True}
