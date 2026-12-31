import type { SiteConfig } from '../../admin/site-settings/core/types.ts';
import type { CmsPage } from '../../admin/pages/core/types.ts';
import type { MediaPublicItem } from '../../admin/media/core/types.ts';
import { headerBrand } from '../parts/header/index.ts';
import { usesOwnLook } from '../parts/look/index.ts';
import { headerExtraLink, headerMenu } from '../parts/menu/header-menu.ts';
import { topLevelLinks } from '../parts/menu/index.ts';
import type { SkinSite } from '../style/index.ts';
import type { Library, LibraryImage } from './library.ts';

const nonblank = (value: unknown): value is string => typeof value === 'string' && value.trim().length > 0;
/**
 * Shared public-library eligibility, before dimension diagnostics.
 * @clause DES-GAL-3
 */
export const galleryPicture = (item: MediaPublicItem) => item.media_type === 'image' && item.media_role === 'media_image' && nonblank(item.collection) && nonblank(item.category) && nonblank(item.slug);

/**
 * Translate public data without routing or mutating it.
 * @clause DES-CMS-1, DES-CMS-3, DES-HDR-3, DES-ORG-2, DES-TPL-5
 */
export function fromCms(site: SiteConfig, pages: CmsPage[], media: MediaPublicItem[], header?: SkinSite['header']): { site: SkinSite; library: Library; problems: string[] } {
  const problems: string[] = [];
  const images: LibraryImage[] = [];
  for (const item of media) {
    if (!galleryPicture(item)) continue;
    const { width, height } = item;
    if (width === null || height === null || !Number.isInteger(width) || !Number.isInteger(height) || width <= 0 || height <= 0) {
      problems.push(`${item.title}: no width or height`);
      continue;
    }
    const medium = item.materials.filter(nonblank).map(value => value.trim()).join(', ');
    const categoryPage = pages.find(page => page.published && page.template === 'media' && page.path === `/${item.collection}/${item.category}`);
    const heading = (categoryPage?.content as { page_header?: { heading?: unknown } } | undefined)?.page_header?.heading;
    const categoryLabel = nonblank(heading) ? heading : categoryPage?.title;
    images.push({ ...(categoryLabel !== undefined ? { categoryLabel } : {}), id: String(item.id), original: item.file_path, width, height, title: item.title, category: item.category!, alt: nonblank(item.alt_text) ? item.alt_text : item.title,
      piece: { ...(medium ? { medium } : {}), ...(nonblank(item.size) ? { size: item.size } : {}), ...(nonblank(item.price) ? { price: item.price } : {}), ...(nonblank(item.description) ? { description: item.description } : {}) } });
  }
  // DES-HDR-3: the site's own extra link follows the menu's pages, drawn like them.
  const extra = headerExtraLink(header);
  return {
    site: { ...(usesOwnLook(site) ? { ownLook: true } : {}), ...(header && { header }),
      menu: [...headerMenu(pages), ...(extra ? [{ ...extra, children: [] }] : [])], ...headerBrand(site), tagline: site.identity.tagline?.trim() || '',
      nav: [...topLevelLinks(pages), ...(extra ? [extra] : [])] },
    library: { site: String(site.id), images }, problems,
  };
}

/**
 * Select Featured pictures, filling a short selection in library order.
 * @clause DES-CMS-2
 */
export function featuredPieces(media: MediaPublicItem[], library: Library): string[] {
  const featured = new Set(media.filter(item => galleryPicture(item) && item.is_featured).map(item => String(item.id)));
  const ids = [...new Set(library.images.map(image => image.id))];
  const selected = ids.filter(id => featured.has(id)).slice(0, 6);
  for (const id of ids) {
    if (selected.length >= 3) break;
    if (!selected.includes(id)) selected.push(id);
  }
  return selected;
}
