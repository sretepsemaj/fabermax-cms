from __future__ import annotations

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text

from app.db import engine
from app.db.migrate import MIGRATIONS_DIR
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages.commands import create_admin_page_db
from app.services.sites.context import use_site
from app.services.sites.queries import get_default_site


def test_review_column_upgrade_downgrade_and_omitted_insert_default(db):
    site = get_default_site(db)
    with use_site(site.id):
        create_admin_page_db(db, CmsPageCreate(title="Existing page", path="/existing", template="content", nav_label=None, seo_title=None, seo_description=None))
    db.close()
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, "0018")
        assert "seo_unchecked" not in {c["name"] for c in inspect(connection).get_columns("cms_pages")}
        assert connection.execute(text("select title from cms_pages where path='/existing'")).scalar() == "Existing page"
        command.upgrade(config, "head")
        column = next(c for c in inspect(connection).get_columns("cms_pages") if c["name"] == "seo_unchecked")
        assert column["nullable"] is False and column["default"] is not None
        assert not connection.execute(text("select seo_unchecked from cms_pages where path='/existing'")).scalar()
        connection.execute(text("insert into cms_pages (site_id,title,path,template,published,show_in_nav,created_at,updated_at) select site_id,'SQL page','/sql',template,published,show_in_nav,created_at,updated_at from cms_pages where path='/existing'"))
        assert not connection.execute(text("select seo_unchecked from cms_pages where path='/sql'")).scalar()
