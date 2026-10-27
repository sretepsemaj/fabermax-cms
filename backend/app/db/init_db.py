from __future__ import annotations

from app.core.config import MIGRATE_ON_START
from app.db.migrate import current_revision, head_revision, migrate_to_head


class DatabaseNotMigratedError(RuntimeError):
    """The database is behind the code and migrating on start is turned off."""


def init_db() -> None:
    """Make sure the database matches the code before the app or a script uses it.

    In development it is migrated here. The live installation sets
    CMS_MIGRATE_ON_START=false and migrates as a deliberate step after a
    backup (app/utils/scripts/migrate.py); then a database that is behind is
    refused instead of changed.
    """
    if MIGRATE_ON_START:
        migrate_to_head()
        return
    current, head = current_revision(), head_revision()
    if current != head:
        raise DatabaseNotMigratedError(
            f"The database is at revision {current or 'none'}, the code needs {head}. "
            "Back it up, then run app/utils/scripts/migrate.py."
        )
