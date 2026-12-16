from alembic import command
from sqlalchemy import inspect, text

from app.db import engine
from app.db.migrate import _config
from app.services.sites.queries import get_default_site


def test_dropdown_backfill_and_reupgrade(db):
    site_id = get_default_site(db).id
    db.close()
    config = _config()
    with engine.begin() as connection:
        config.attributes['connection'] = connection
        command.downgrade(config, '0019')
        connection.execute(text("""insert into cms_pages
            (site_id, title, path, template, published, show_in_nav, created_at, updated_at)
            values (:site_id, 'Existing', '/existing', 'content', true, true, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """), {'site_id': site_id})
        for upgrade in range(2):
            assert 'show_children_as_dropdown' not in {c['name'] for c in inspect(connection).get_columns('cms_pages')}
            command.upgrade(config, 'head')
            assert connection.execute(text("select show_children_as_dropdown from cms_pages where path='/existing'")).scalar_one()
            if upgrade == 0:
                command.downgrade(config, '0019')
