import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { Library } from './library.ts';

export type MappingReason = 'unsupported_section' | 'missing_photo' | 'too_many_pictures' | 'missing_text' | 'unsafe_link' | 'invalid_value' | 'missing_title' | 'no_pictures';
export interface MappingDetails {
  pagePath?: string;
  sectionPosition?: number;
  sectionId?: string;
  reasonCode?: MappingReason;
}

/** A data incompatibility, not a renderer/programming failure.
 * @clause DES-ALL-2
 */
export class MappingError extends Error implements MappingDetails {
  public pagePath?: string;
  public sectionPosition?: number;
  public sectionId?: string;
  public reasonCode?: MappingReason;

  constructor(message: string, details: MappingDetails = {}) {
    super(message);
    Object.assign(this, details);
  }

  /** Attach saved CMS context at a boundary without changing the original failure. */
  withContext(details: MappingDetails): this {
    this.pagePath ??= details.pagePath;
    this.sectionPosition ??= details.sectionPosition;
    this.sectionId ??= details.sectionId;
    return this;
  }
}
export const nonblank = (value: unknown): value is string => typeof value === 'string' && !!value.trim();

/** Resolve section photos into an isolated library; never replace gallery records.
 * @clause DES-ALL-2, DES-MAP-3
 */
export function pagePhotos(library: Library, media: MediaPublicItem[]) {
  const images = [...library.images];
  const local: Library = { ...library, images };
  return {
    library: local,
    add(photo: unknown, context: string, preferSectionAlt = false): string {
      const value = photo as { path?: unknown; alt?: unknown; link?: unknown } | null;
      const path = value?.path;
      if (value?.link != null && value.link !== '') throw new MappingError(`${context}: photo ${String(path)} link cannot be represented`, { reasonCode: 'unsafe_link' });
      const item = media.find(item => item.media_type === 'image' && item.file_path === path);
      if (!item) throw new MappingError(`${context}: missing photo ${String(path)}`, { reasonCode: 'missing_photo' });
      const { width, height } = item;
      if (!Number.isInteger(width) || !Number.isInteger(height) || width! <= 0 || height! <= 0) throw new MappingError(`${context}: photo ${String(path)} has unusable dimensions`, { reasonCode: 'missing_photo' });
      const alt = preferSectionAlt && nonblank(value?.alt) ? value.alt : nonblank(item.alt_text) ? item.alt_text : nonblank(value?.alt) ? value.alt : item.title;
      if (!nonblank(alt)) throw new MappingError(`${context}: photo ${String(path)} has no usable alt text or title`, { reasonCode: 'missing_text' });
      let id = `page-photo:${item.id}:${local.images.length}`;
      while (local.images.some(image => image.id === id)) id += ':';
      images.push({ id, original: item.file_path, width: width!, height: height!, title: item.title, category: 'site', alt });
      return id;
    },
  };
}
