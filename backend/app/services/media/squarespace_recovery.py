"""Deterministic, site-scoped gallery matching and atomic application."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media, Site
from app.services.media.squarespace_details import parse_details


def _title(value: str) -> str:
    return ' '.join(value.split()).casefold()


# @clause MED-SQS-1
def recover_details_db(db: Session, site_slug: str, folder: Path, *, apply: bool = False) -> dict[str, Any]:
    """Own one transaction; any parse, flush or commit failure rolls it all back."""
    try:
        site = db.scalar(select(Site).where(Site.slug == site_slug))
        if site is None:
            raise ValueError(f"Unknown site: {site_slug}")
        pieces = db.scalars(select(Media).where(
            Media.site_id == site.id, Media.is_deleted.is_(False),
            Media.media_type == 'image', Media.media_role == 'media_image',
        ).order_by(Media.id)).all()
        records: list[dict[str, Any]] = []
        proposed: dict[int, dict[str, Any]] = {}
        for path in sorted(folder.glob('*.json')):
            category = path.stem.removesuffix('-series')
            for index, item in enumerate(json.loads(path.read_text(encoding='utf-8'))['items']):
                title = item.get('title', '')
                matches = [p for p in pieces if p.category == category and _title(p.title) == _title(title)]
                details = parse_details(item.get('body') or '')
                record: dict[str, Any] = {'source': path.name, 'item': index, 'category': category, 'title': title,
                                             'matches': [{'id': p.id, 'file_key': p.file_key, 'title': p.title} for p in matches]}
                records.append(record)
                if len(matches) != 1:
                    record['status'] = 'unmatched' if not matches else 'ambiguous'
                    continue
                piece = matches[0]
                before = proposed.get(piece.id, {
                    'size': piece.size, 'price': piece.price,
                    'materials': list(piece.materials_json), 'description': piece.description,
                })
                record.update(before=before, after=details if details is not None else before)
                if details is None:
                    record['status'] = 'empty-body skip'
                    continue
                record['status'] = 'change'
                proposed[piece.id] = dict(details)
        totals = dict(Counter(record['status'] for record in records))
        totals['total'] = len(records)
        if apply:
            for piece in pieces:
                if piece.id in proposed:
                    details = proposed[piece.id]
                    piece.size = details['size']
                    piece.price = details['price']
                    piece.description = details['description']
                    piece.materials_json = details['materials']
            db.commit()
        else:
            db.rollback()
        return {'mode': 'applied' if apply else 'dry-run proposed', 'items': records, 'totals': totals}
    except Exception:
        db.rollback()
        raise
