"""A Home needs a real public picture even on a site without uploads yet."""
from contextlib import contextmanager
from uuid import uuid4

from PIL import Image, ImageDraw
from sqlalchemy import select

from app.models import Media
from app.services.media._storage import get_image_media_storage_for_role
from app.services.sites.context import active_site


@contextmanager
def starter_cover(db):
    site = active_site(db)
    existing = db.scalar(select(Media).where(
        Media.site_id == site.id, Media.status == 'published', Media.is_deleted.is_(False),
        Media.media_type == 'image', Media.file_path != '', Media.width > 0, Media.height > 0,
    ).order_by(Media.sort_order, Media.id).limit(1))
    if existing:
        yield {'source': 'path', 'path': existing.file_path, 'alt': existing.alt_text or existing.title or 'Studio picture'}
        return

    # An original abstract sample, not a fake URL or a photo borrowed from another site.
    directory, _, base = get_image_media_storage_for_role(site.public_id, 'content_image')
    key = 'starter-' + uuid4().hex
    file = directory / (key + '.webp')
    image = Image.new('RGB', (960, 640), '#ebe5d8')
    draw = ImageDraw.Draw(image)
    draw.ellipse((180, 110, 530, 460), fill='#b77759')
    draw.rectangle((440, 280, 740, 560), fill='#42675e')
    alt = 'Terracotta circle and evergreen square on a cream background'
    path = base + '/webp/' + file.name
    try:
        image.save(file, 'WEBP')
        db.add(Media(site_id=site.id, file_key=key, file_path=path, width=image.width, height=image.height,
                     media_role='content_image', status='published', slug=key, title='Studio shapes',
                     alt_text=alt, mime_type='image/webp', file_size=file.stat().st_size))
        db.flush()
        yield {'source': 'path', 'path': path, 'alt': alt}
    except BaseException:
        file.unlink(missing_ok=True)
        raise
