import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { Library } from './library.ts';

/** A data incompatibility, not a renderer/programming failure. */
export class MappingError extends Error {}
export const nonblank = (value: unknown): value is string => typeof value === 'string' && !!value.trim();

/** Resolve section photos into an isolated library; never replace gallery records.
 * @clause DES-MAP-3
 */
export function pagePhotos(library: Library, media: MediaPublicItem[]) {
  const images = [...library.images];
  const local: Library = { ...library, images };
  return {
    library: local,
    add(photo: unknown, context: string, preferSectionAlt = false): string {
      const value = photo as { path?: unknown; alt?: unknown; link?: unknown } | null;
      const path = value?.path;
      if (value?.link != null && value.link !== '') throw new MappingError(`${context}: photo ${String(path)} link cannot be represented`);
      const item = media.find(item => item.media_type === 'image' && item.file_path === path);
      if (!item) throw new MappingError(`${context}: missing photo ${String(path)}`);
      const { width, height } = item;
      if (!Number.isInteger(width) || !Number.isInteger(height) || width! <= 0 || height! <= 0) throw new MappingError(`${context}: photo ${String(path)} has unusable dimensions`);
      const alt = preferSectionAlt && nonblank(value?.alt) ? value.alt : nonblank(item.alt_text) ? item.alt_text : nonblank(value?.alt) ? value.alt : item.title;
      if (!nonblank(alt)) throw new MappingError(`${context}: photo ${String(path)} has no usable alt text or title`);
      let id = `page-photo:${item.id}:${local.images.length}`;
      while (local.images.some(image => image.id === id)) id += ':';
      images.push({ id, original: item.file_path, width: width!, height: height!, title: item.title, category: 'site', alt });
      return id;
    },
  };
}
