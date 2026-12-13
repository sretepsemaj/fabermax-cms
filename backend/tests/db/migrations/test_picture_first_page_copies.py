from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import inspect

from app.db import engine
from app.db.migrate import _config, _run


def test_migration_upgrade_downgrade_reupgrade(fresh_db):
    table = "picture_first_page_copies"
    assert table in inspect(engine).get_table_names()
    revision = ScriptDirectory.from_config(_config()).get_revision("0018")
    assert revision is not None and isinstance(revision.down_revision, str)
    _run(command.downgrade, revision.down_revision)
    assert table not in inspect(engine).get_table_names()
    _run(command.upgrade, "0018")
    schema = inspect(engine)
    assert {c["name"] for c in schema.get_columns(table)} == {"site_id", "path", "html", "html_sha256", "drawn_at"}
    assert set(schema.get_pk_constraint(table)["constrained_columns"]) == {"site_id", "path"}
    assert schema.get_foreign_keys(table)[0].get("options", {}).get("ondelete") == "CASCADE"
    _run(command.upgrade, "head")
