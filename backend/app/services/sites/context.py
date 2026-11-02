from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from sqlalchemy.orm import Session

from app.models import Site
from app.services.sites.queries import find_default_site, get_default_site

# The site the current request works on. Services read it through
# active_site_id() and filter every query on site content by it. API requests
# set it in app/api/deps.py after checking the user's access; scripts and code
# outside a request fall back to the default site.
_active_site_id: ContextVar[int | None] = ContextVar("active_site_id", default=None)


def active_site_id(db: Session) -> int:
    site_id = _active_site_id.get()
    return site_id if site_id is not None else get_default_site(db).id


def existing_site_id(db: Session) -> int | None:
    """The selected site, without creating a default on a fresh installation."""
    if (site_id := _active_site_id.get()) is not None:
        return site_id
    site = find_default_site(db)
    return site.id if site else None


def bound_site_id() -> int | None:
    """The site bound to this request, without the default-site fallback or a database."""
    return _active_site_id.get()


def bind_site(site_id: int) -> None:
    """Set the site for the rest of the current request.

    Each request runs in its own context, so the value ends with the request
    and is never reset by hand.
    """
    _active_site_id.set(site_id)


@contextmanager
def use_site(site_id: int) -> Iterator[None]:
    """Run a block of service calls on one site."""
    token = _active_site_id.set(site_id)
    try:
        yield
    finally:
        _active_site_id.reset(token)


def active_site(db: Session) -> Site:
    site = db.get(Site, active_site_id(db))
    if site is None:
        raise LookupError("The active site no longer exists")
    return site
