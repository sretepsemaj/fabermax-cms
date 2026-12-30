import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { OwnHomeSlide } from '../page-kinds/home/own.ts';
import { MappingError, nonblank } from './page-photos.ts';

/** Explicit Home selections are not gallery pieces; validate every saved entry.
 * @clause DES-ALL-2, DES-HOM-1
 */
export function homePhotos(photos: unknown[], media: MediaPublicItem[], section: string, imageUrl: (path: string) => string): OwnHomeSlide[] {
  if (photos.length > 12) throw new MappingError(`${section} picture 13: more than twelve (12) pictures`, { reasonCode: 'too_many_pictures' });
  return Array.from(photos, (entry, index) => {
    const where = `${section} picture ${index + 1}`;
    const item = entry as { photo?: { path?: unknown; alt?: unknown }; title?: unknown; label?: unknown } | null;
    const photo = item?.photo;
    if (!nonblank(photo?.path)) throw new MappingError(`${where}: missing photo path`, { reasonCode: 'missing_photo' });
    if (!nonblank(photo?.alt)) throw new MappingError(`${where}: missing photo alt`, { reasonCode: 'missing_text' });
    const found = media.find(image => image.file_path === photo.path);
    if (!found) throw new MappingError(`${where}: missing media for ${photo.path}`, { reasonCode: 'missing_photo' });
    const { width, height } = found;
    if (!Number.isInteger(width) || !Number.isInteger(height) || width! <= 0 || height! <= 0) throw new MappingError(`${where}: invalid photo dimensions`, { reasonCode: 'missing_photo' });
    return { src: imageUrl(photo.path), alt: photo.alt, width: width!, height: height!,
      ...(nonblank(item?.title) ? { title: item.title } : {}), ...(nonblank(item?.label) ? { label: item.label } : {}) };
  });
}
