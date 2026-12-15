import type { SiteConfig } from '../../features/siteConfig/core/types.ts';
import type { CmsPage } from '../../features/pages/core/types.ts';
import type { MediaPublicItem } from '../../features/media/core/types.ts';
import type { SkinSite } from './skin/index.ts';
import type { Library, LibraryImage } from './library.ts';

const nonblank = (value: unknown): value is string => typeof value === 'string' && value.trim().length > 0;
/**
 * Shared public-library eligibility, before dimension diagnostics.
 * @clause DES-GAL-3
 */
export const galleryPicture = (item: MediaPublicItem) => item.media_type === 'image' && item.media_role === 'media_image' && nonblank(item.collection) && nonblank(item.category) && nonblank(item.slug);

/**
 * Translate public data without routing or mutating it.
 * @clause DES-CMS-1, DES-CMS-3, DES-HDR-1, DES-TPL-5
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
  return {
    site: { ...(site.identity.look === 'own' ? { ownLook: true, header } : {}), name: site.identity.site_name, tagline: site.identity.tagline?.trim() || '',
      ...(nonblank(site.identity.logo_path) ? { logo: { src: site.identity.logo_path, alt: nonblank(site.identity.logo_alt_text) ? site.identity.logo_alt_text : site.identity.site_name } } : {}),
      nav: pages.filter(page => page.published && page.show_in_nav && page.nav_parent_id == null)
      .sort((a, b) => (a.nav_order ?? Infinity) - (b.nav_order ?? Infinity) || a.id - b.id)
      .map(page => ({ label: nonblank(page.nav_label) ? page.nav_label : page.title, path: page.path })) },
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
