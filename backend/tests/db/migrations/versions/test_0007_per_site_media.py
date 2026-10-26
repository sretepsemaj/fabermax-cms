from __future__ import annotations

import json
from typing import Any

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core import config
from app.db import engine
from app.db.migrate import MIGRATIONS_DIR
from tests.support.db import sqlite_only

pytestmark = sqlite_only

REVISION = "0007"
PUBLIC_ID = "11111111-2222-3333-4444-555555555555"
OLD_URL = "/media/images/library/webp/bowl.webp"
NEW_URL = f"/media/sites/{PUBLIC_ID}/images/library/webp/bowl.webp"


def _alembic(alembic_command: Any, revision: str) -> None:
    cfg = Config()
    cfg.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        cfg.attributes["connection"] = connection
        alembic_command(cfg, revision)


def _scalar(sql: str) -> Any:
    with engine.connect() as connection:
        return connection.execute(text(sql)).scalar()


def _seed_old_layout() -> None:
    """Revision 0006 state of an existing installation: site 1 and media in <media>/images."""
    _alembic(command.downgrade, "0006")
    old_file = config.MEDIA_DIR / "images" / "library" / "webp" / "bowl.webp"
    old_file.parent.mkdir(parents=True)
    old_file.write_bytes(b"bowl-image")
    content = {"schema": "page.sections.v1", "sections": [{"content": {"image": {"path": OLD_URL}}}]}
    with engine.begin() as connection:
        connection.execute(text(
            "insert into sites (id, public_id, slug, name, created_at, updated_at) "
            f"values (1, '{PUBLIC_ID}', 'wendy', 'Wendy', '2026-01-01', '2026-01-01')"
        ))
        connection.execute(text(
            "insert into media (site_id, file_key, media_type, media_role, status, is_featured, file_path, thumb_path, "
            "slug, title, description, alt_text, detail_display_preset, tags_json, materials_json, sort_order, is_deleted, "
            "created_at, updated_at) values (1, 'bowl', 'image', 'media_image', 'published', 0, :path, :path, "
            "'bowl', 'Bowl', '', '', 'square', '[]', '[]', 0, 0, '2026-01-01', '2026-01-01')"
        ), {"path": OLD_URL})
        connection.execute(text(
            "insert into cms_pages (site_id, title, path, template, published, show_in_nav, content_json, created_at, updated_at) "
            "values (1, 'Series', '/series', 'content', 1, 1, :content, '2026-01-01', '2026-01-01')"
        ), {"content": json.dumps(content)})


def test_upgrade_copies_files_and_rewrites_urls(fresh_db: None) -> None:
    _seed_old_layout()

    _alembic(command.upgrade, REVISION)

    new_file = config.MEDIA_DIR / "sites" / PUBLIC_ID / "images" / "library" / "webp" / "bowl.webp"
    assert new_file.read_bytes() == b"bowl-image"
    assert (config.MEDIA_DIR / "images" / "library" / "webp" / "bowl.webp").is_file()  # original kept
    assert _scalar("select file_path from media") == NEW_URL
    assert _scalar("select thumb_path from media") == NEW_URL
    assert NEW_URL in _scalar("select content_json from cms_pages")
    assert OLD_URL not in _scalar("select content_json from cms_pages")


def test_downgrade_points_urls_back_and_keeps_later_uploads(fresh_db: None) -> None:
    _seed_old_layout()
    _alembic(command.upgrade, REVISION)
    later = config.MEDIA_DIR / "sites" / PUBLIC_ID / "images" / "library" / "webp" / "later.webp"
    later.write_bytes(b"uploaded-after-upgrade")

    _alembic(command.downgrade, "0006")

    assert _scalar("select file_path from media") == OLD_URL
    assert OLD_URL in _scalar("select content_json from cms_pages")
    assert (config.MEDIA_DIR / "images" / "library" / "webp" / "later.webp").read_bytes() == b"uploaded-after-upgrade"


def test_installation_without_site_1_is_left_alone(fresh_db: None) -> None:
    _alembic(command.downgrade, "0006")

    _alembic(command.upgrade, REVISION)

    assert not (config.MEDIA_DIR / "sites").exists()
