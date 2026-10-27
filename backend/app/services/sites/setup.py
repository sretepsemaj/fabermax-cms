from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Site
from app.services.site_config.commands import create_default_site_config_row
from app.services.sites.commands import create_site
from app.services.sites.context import use_site


def create_new_site(db: Session, *, name: str, slug: str | None = None) -> Site:
    """A new site ready to edit, with its own name in its site settings.

    Its other settings rows are created with their defaults on first use.
    """
    site = create_site(db, name=name, slug=slug)
    with use_site(site.id):
        config = create_default_site_config_row(db)
        config.identity_json = {**config.identity_json, "site_name": site.name}
        db.commit()
    return site
