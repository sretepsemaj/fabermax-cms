"""sites

Revision ID: 0006
Revises: 0005
Create Date: 2026-10-26

Tenancy plan Phase 4: every content row now belongs to a site.

- New tables: sites, site_memberships, site_domains, site_publish_targets.
- admin_users.is_platform_operator (false for everyone; set it explicitly).
- The per-site settings tables get their schema-standard names:
  header_nav -> header_nav_settings, footer -> footer_settings,
  site_config -> site_config_settings. Renamed in place, rows kept.
- An existing installation (any content row) gets site 1, named after its
  site config, and every content row is assigned to it. Its publish target is
  the GitHub repository the export used before: the FABERMAX_EXPORT_* overrides
  when set, otherwise the previously hard-coded defaults. An empty database
  gets no site; the app creates one on first use.
- site_id is then required on cms_pages, media, site_profiles and the three
  settings tables; page paths and media file keys are unique per site, and
  each settings table holds one row per site.

Downgrade reverses every step. It fails if two sites share a page path or a
media file key, since those were globally unique before.
"""

from __future__ import annotations

import json
import logging
import os
import re
import uuid
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

logger = logging.getLogger("alembic.runtime.migration")

RENAMED_TABLES = {
    "header_nav": "header_nav_settings",
    "footer": "footer_settings",
    "site_config": "site_config_settings",
}
# Tables that hold one row per site.
SETTINGS_TABLES = ("header_nav_settings", "footer_settings", "site_config_settings", "site_profiles")
SITE_OWNED_TABLES = ("cms_pages", "media", *SETTINGS_TABLES)

# The publish target the export used before it was stored per site.
LEGACY_PUBLISH_TARGET = {
    "owner": "wendyfostercreative",
    "repo": "wendyfostercreative-site",
    "remote_url": "git@github.com:wendyfostercreative/wendyfostercreative-site.git",
}


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def _create_site_tables() -> None:
    op.create_table(
        "sites",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("public_id", sa.String(length=36), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("sites") as batch_op:
        batch_op.create_index("ix_sites_public_id", ["public_id"], unique=True)
        batch_op.create_index("ix_sites_slug", ["slug"], unique=True)

    op.create_table(
        "site_domains",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("site_id", sa.Integer(), nullable=False),
        sa.Column("hostname", sa.String(length=255), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("site_domains") as batch_op:
        batch_op.create_index("ix_site_domains_hostname", ["hostname"], unique=True)
        batch_op.create_index("ix_site_domains_site_id", ["site_id"], unique=False)

    op.create_table(
        "site_memberships",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("site_id", sa.Integer(), nullable=False),
        sa.Column("admin_user_id", sa.Integer(), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(["admin_user_id"], ["admin_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("site_id", "admin_user_id", name="uq_site_memberships_site_user"),
    )
    with op.batch_alter_table("site_memberships") as batch_op:
        batch_op.create_index("ix_site_memberships_admin_user_id", ["admin_user_id"], unique=False)
        batch_op.create_index("ix_site_memberships_site_id", ["site_id"], unique=False)

    op.create_table(
        "site_publish_targets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("site_id", sa.Integer(), nullable=False),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("owner", sa.String(length=255), nullable=False),
        sa.Column("repo", sa.String(length=255), nullable=False),
        sa.Column("remote_url", sa.String(length=512), nullable=False),
        sa.Column("branch", sa.String(length=255), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("site_publish_targets") as batch_op:
        batch_op.create_index("ix_site_publish_targets_site_id", ["site_id"], unique=True)


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "site"


def _create_existing_site(conn: sa.Connection) -> int | None:
    """Site 1 for an installation that already has content; None for an empty one."""
    has_content = any(
        conn.execute(sa.text(f'select 1 from "{table}" limit 1')).first() is not None
        for table in SITE_OWNED_TABLES
    )
    if not has_content:
        return None

    identity = conn.execute(sa.text("select identity_json from site_config_settings limit 1")).scalar()
    try:
        name = str((json.loads(identity) if isinstance(identity, str) else identity or {}).get("site_name") or "")
    except (TypeError, ValueError, AttributeError):
        name = ""
    name = name.strip() or "My Site"

    now = sa.func.current_timestamp()
    conn.execute(
        sa.table(
            "sites",
            sa.column("id"), sa.column("public_id"), sa.column("slug"), sa.column("name"),
            sa.column("created_at"), sa.column("updated_at"),
        ).insert().values(id=1, public_id=str(uuid.uuid4()), slug=_slugify(name), name=name, created_at=now, updated_at=now)
    )
    owner = os.environ.get("FABERMAX_EXPORT_REPO_OWNER", LEGACY_PUBLISH_TARGET["owner"])
    repo = os.environ.get("FABERMAX_EXPORT_REPO_NAME", LEGACY_PUBLISH_TARGET["repo"])
    remote_url = os.environ.get("FABERMAX_EXPORT_REMOTE_URL", LEGACY_PUBLISH_TARGET["remote_url"])
    conn.execute(
        sa.table(
            "site_publish_targets",
            sa.column("site_id"), sa.column("provider"), sa.column("owner"), sa.column("repo"),
            sa.column("remote_url"), sa.column("branch"), sa.column("created_at"), sa.column("updated_at"),
        ).insert().values(
            site_id=1, provider="github", owner=owner, repo=repo, remote_url=remote_url,
            branch="main", created_at=now, updated_at=now,
        )
    )
    logger.info("Created site 1 %r (%s) for the existing content; publish target %s/%s", name, _slugify(name), owner, repo)
    return 1


def upgrade() -> None:
    _create_site_tables()

    with op.batch_alter_table("admin_users") as batch_op:
        batch_op.add_column(
            sa.Column("is_platform_operator", sa.Boolean(), nullable=False, server_default=sa.false())
        )

    for old, new in RENAMED_TABLES.items():
        op.rename_table(old, new)

    conn = op.get_bind()
    site_id = _create_existing_site(conn)

    for table in SITE_OWNED_TABLES:
        with op.batch_alter_table(table) as batch_op:
            batch_op.add_column(sa.Column("site_id", sa.Integer(), nullable=True))
        if site_id is not None:
            conn.execute(sa.text(f'update "{table}" set site_id = :site_id'), {"site_id": site_id})

        with op.batch_alter_table(table) as batch_op:
            batch_op.alter_column("site_id", existing_type=sa.Integer(), nullable=False)
            batch_op.create_index(f"ix_{table}_site_id", ["site_id"], unique=False)
            batch_op.create_foreign_key(f"fk_{table}_site_id", "sites", ["site_id"], ["id"], ondelete="CASCADE")
            if table == "cms_pages":
                batch_op.drop_index("ix_cms_pages_path")
                batch_op.create_index("ix_cms_pages_path", ["path"], unique=False)
                batch_op.create_unique_constraint("uq_cms_pages_site_path", ["site_id", "path"])
            elif table == "media":
                batch_op.drop_index("ix_media_file_key")
                batch_op.create_index("ix_media_file_key", ["file_key"], unique=False)
                batch_op.create_unique_constraint("uq_media_site_file_key", ["site_id", "file_key"])
            else:
                batch_op.create_unique_constraint(f"uq_{table}_site", ["site_id"])


def downgrade() -> None:
    for table in SITE_OWNED_TABLES:
        with op.batch_alter_table(table) as batch_op:
            if table == "cms_pages":
                batch_op.drop_constraint("uq_cms_pages_site_path", type_="unique")
                batch_op.drop_index("ix_cms_pages_path")
                batch_op.create_index("ix_cms_pages_path", ["path"], unique=True)
            elif table == "media":
                batch_op.drop_constraint("uq_media_site_file_key", type_="unique")
                batch_op.drop_index("ix_media_file_key")
                batch_op.create_index("ix_media_file_key", ["file_key"], unique=True)
            else:
                batch_op.drop_constraint(f"uq_{table}_site", type_="unique")
            batch_op.drop_constraint(f"fk_{table}_site_id", type_="foreignkey")
            batch_op.drop_index(f"ix_{table}_site_id")
            batch_op.drop_column("site_id")

    for old, new in RENAMED_TABLES.items():
        op.rename_table(new, old)

    with op.batch_alter_table("admin_users") as batch_op:
        batch_op.drop_column("is_platform_operator")

    for table, indexes in [
        ("site_publish_targets", ["ix_site_publish_targets_site_id"]),
        ("site_memberships", ["ix_site_memberships_site_id", "ix_site_memberships_admin_user_id"]),
        ("site_domains", ["ix_site_domains_site_id", "ix_site_domains_hostname"]),
        ("sites", ["ix_sites_slug", "ix_sites_public_id"]),
    ]:
        with op.batch_alter_table(table) as batch_op:
            for index in indexes:
                batch_op.drop_index(index)
        op.drop_table(table)
