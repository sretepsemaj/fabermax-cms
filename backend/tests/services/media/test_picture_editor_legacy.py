from sqlalchemy import select

from app.models import Media
from app.schemas.media import MediaUploadFields
from app.services.media.images.uploads import process_upload_db
from tests.support.helpers.site_import import png_bytes


def test_picture_metadata_edit_and_clear_keep_undrawn_values(db, operator_client):
    item = process_upload_db(db, request=MediaUploadFields(media_role='media_image', title='Portrait',
                             detail_display_preset='vertical', tags='old, studio'), raw=png_bytes(), content_type='image/png')
    row = db.scalar(select(Media).where(Media.file_key == item['file_key']))
    for description in ('In the studio', ''):
        response = operator_client.post(f'/api/admin/v1/media/{row.file_key}/save', data={'description': description})
        assert response.status_code == 200, response.text
        db.refresh(row)
        assert row.description == description
        assert row.detail_display_preset == 'vertical'
        assert row.tags_json == ['old', 'studio']
