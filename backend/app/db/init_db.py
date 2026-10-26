from __future__ import annotations

from app.db.migrate import migrate_to_head


def init_db() -> None:
    migrate_to_head()
