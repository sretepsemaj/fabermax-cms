"""DES-GAL-3: reserve only new gallery addresses, never repair legacy rows."""
from sqlalchemy import select

from app.models import Media
from app.schemas.media import MediaUpdate, MediaUploadFields
from app.services.media._paths import ensure_unique_slug_db
from app.services.media.commands import save_admin_media_db
from app.services.media.images.uploads import process_upload_db
from app.services.site_import.apply.prepared import prepare_import
from app.services.site_import.apply.specs import ApplySpec, MediaSpec
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from tests.support.helpers.site_import import FixtureFetcher, png_bytes
from tests.support.payloads.section_builder import seed_piece


def upload(db, title):
    return process_upload_db(db, request=MediaUploadFields(
        media_role="media_image", status="published", title=title,
        alt_text="Synthetic picture", collection="work", category="studies"),
        raw=png_bytes(), content_type="image/png")


def test_reserved_all_keeps_suffix_namespace_deleted_and_exclusion_rules(db):
    assert ensure_unique_slug_db(db, "work", "studies", "ALL") == "all-2"
    row = seed_piece(db, key="all-2", collection="work", category="studies")
    assert ensure_unique_slug_db(db, "work", "studies", "All") == "all-3"
    assert ensure_unique_slug_db(db, "WORK", "STUDIES", "All") == "all-3"
    assert ensure_unique_slug_db(db, "work", "studies", "All", exclude_id=row.id) == "all-2"
    assert ensure_unique_slug_db(db, "other", "studies", "All") == "all-2"
    assert ensure_unique_slug_db(db, "work", "other", "All") == "all-2"
    assert ensure_unique_slug_db(db, None, None, "All") == "all"
    assert ensure_unique_slug_db(db, "work", "studies", "Ordinary title") == "ordinary-title"
    other = create_site(db, name="Other artist")
    with use_site(other.id):
        assert ensure_unique_slug_db(db, "work", "studies", "All") == "all-2"
    row.is_deleted = True
    db.commit()
    assert ensure_unique_slug_db(db, "work", "studies", "All") == "all-2"


def test_upload_rename_and_unrelated_legacy_save(db):
    first = upload(db, "All")
    second = upload(db, "Other")
    assert first["slug"] == "all-2"
    assert save_admin_media_db(db, second["file_key"], update=MediaUpdate(title="ALL"), raw=None, content_type=None)["slug"] == "all-3"
    legacy = upload(db, "Old picture")
    row = db.scalar(select(Media).where(Media.file_key == legacy["file_key"]))
    row.slug = "all"
    db.commit()
    assert save_admin_media_db(db, legacy["file_key"], update=MediaUpdate(description="Unrelated"), raw=None, content_type=None)["slug"] == "all"
    assert save_admin_media_db(db, legacy["file_key"], update=MediaUpdate(title="All"), raw=None, content_type=None)["slug"] == "all-4"


def test_import_read_only_reservations_include_batch_and_survivors(db):
    upload(db, "All")
    before = [(m.id, m.slug) for m in db.scalars(select(Media).order_by(Media.id))]
    spec = ApplySpec(media=[MediaSpec(key=f"new-{i}", image_url=f"https://fixture.invalid/{i}.png",
        media_role="media_image", title="All", alt_text="Whole picture", collection="work", category="studies") for i in range(2)])
    for fresh, expected in [(False, ["all-3", "all-4"]), (True, ["all-2", "all-3"])]:
        result = prepare_import(db, spec, FixtureFetcher(), fresh=fresh, replace=False)
        assert not result.issues
        assert [row.slug for row, _ in result.images.values()] == expected
        assert [(m.id, m.slug) for m in db.scalars(select(Media).order_by(Media.id))] == before
