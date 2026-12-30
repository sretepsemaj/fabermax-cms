import type { CmsPage } from '../../features/pages/core/types.ts';
import type { MediaPublicItem } from '../../features/media/core/types.ts';
import { isGalleryChild } from '../parts/menu/index.ts';
import { galleryPicture } from './cms.ts';

/** Raw eligibility precedes dimension validation: broken pictures must not disappear.
 * @clause DES-GAL-3
 */
export function galleryPictures(media: MediaPublicItem[], path: string): MediaPublicItem[] {
  return media.filter(item => galleryPicture(item) && `/${item.collection}/${item.category}` === path);
}

/** Only published leaf galleries have grids; ordinary CMS reservations still win.
 * Legacy picture slug `all` deliberately does not reserve this address.
 * @clause DES-GAL-3
 */
export function galleryForAll(pages: CmsPage[], media: MediaPublicItem[], path: string): CmsPage | undefined {
  if (!/^\/[^/]+\/[^/]+\/all$/.test(path) || pages.some(page => page.path === path)) return undefined;
  const gallery = pages.find(page => page.published && page.template === 'media' && page.path === path.slice(0, -4));
  if (!gallery || pages.some(page => isGalleryChild(page, gallery))) return undefined;
  return galleryPictures(media, gallery.path).length ? gallery : undefined;
}

/** Shared visitor/checker/static enumeration, in saved page order.
 * @clause DES-GAL-3
 */
export function galleryAllPaths(pages: CmsPage[], media: MediaPublicItem[]): string[] {
  return [...new Set(pages.map(page => `${page.path}/all`).filter(path => galleryForAll(pages, media, path)))];
}
