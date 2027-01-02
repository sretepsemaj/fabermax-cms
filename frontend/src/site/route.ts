import { applyOwnLook } from './parts/look/index.ts';
import { applyHeaderStyles } from './parts/header/settings.ts';
import { addressLogo } from './parts/header/index.ts';
import type { LookHeader } from './parts/header/lettering.ts';
import { footerDisplay, applyFooterStyles, type FooterOptions } from './parts/footer/index.ts';
import { galleryChildren, homeFallback, menuLabel, relatedPages } from './parts/menu/index.ts';
import type { SiteConfig } from '../admin/site-settings/core/types.ts';
import type { CmsPage } from '../admin/pages/core/types.ts';
import type { MediaPublicItem } from '../admin/media/core/types.ts';
import type { Library, LibraryImage } from './read/library.ts';
import type { PageHead } from './page-kinds/page-head.ts';
import { fromCms, featuredPieces } from './read/cms.ts';
import { renderHome } from './page-kinds/home/index.ts';
import { homePhotos } from './read/home-photos.ts';
import { doorsPosition, homeDoors, renderDoorways, type DoorsPosition } from './page-kinds/home/doors.ts';
import { renderMediaCategory, renderMediaIndex, renderMediaPiece } from './page-kinds/media/index.ts';
import type { MediaHeaderLink } from './page-kinds/media/header.ts';
import { renderContentStory } from './page-kinds/content/index.ts';
import { MappingError, nonblank } from './read/page-photos.ts';
import { mapSections, sectionsOf, sitePath } from './read/sections.ts';
import { pictureFirstDraws } from './draws.ts';
import { galleryForAll, galleryPictures } from './read/gallery.ts';
import { renderMediaAll, renderGalleryGrid } from './page-kinds/media/all.ts';

const esc = (value: string) => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const heading = (page: CmsPage): string => {
  const value = (page.content as { page_header?: { heading?: unknown } })?.page_header?.heading;
  if (nonblank(value)) return value;
  if (!nonblank(page.title)) throw new MappingError(`${page.path}: missing heading/title`, { pagePath: page.path, reasonCode: 'missing_title' });
  return page.title;
};
const mediaPath = (item: MediaPublicItem) => `/${item.collection}/${item.category}/${item.slug}`;
/** A Home with a words section (slot_section.text) is a words-only Home, drawn as a story page.
 * @clause DES-HOM-4
 * @clause DES-HOM-4 */
export const wordsOnlyHome = (page: CmsPage): boolean => {
  const sections = Array.isArray(page.content) ? undefined : page.content?.sections;
  return Array.isArray(sections) && sections.some((section: any) => section?.type === 'slot_section' && section?.layout === 'slot_section.text');
};
/** @clause DES-ALL-2 */
export type SitePageResult = { kind: 'page'; status: 200; html: string } | { kind: 'not_found' } | { kind: 'classic'; reason: string; error: MappingError };

/** Portable CMS routing; only explicit data incompatibilities fall back to Classic.
 * @clause DES-ALL-2, DES-ALL-3, DES-CON-2, DES-CRD-7, DES-GAL-1, DES-GAL-2, DES-GAL-3, DES-GAL-5, DES-HOM-1, DES-HOM-2, DES-HOM-4, DES-LOOK-1, DES-LOOK-3, DES-MAP-1, DES-ORG-1, DES-ORG-2, DES-PCE-2, DES-PRT-2, DES-SUB-1, DES-TTL-1
 */
export async function renderSitePage(input: {
  site: SiteConfig; pages: CmsPage[]; media: MediaPublicItem[]; path: string;
  page?: PageHead; href?: (sitePath: string) => string; imageUrl?: (filePath: string) => string;
  footer?: FooterOptions;
  header?: LookHeader;
}): Promise<SitePageResult> {
  const translated = fromCms(input.site, input.pages, input.media, input.header), library = translated.library;
  const site = { ...addressLogo(translated.site, input.imageUrl), ...footerDisplay(input.footer) };
  const pages = input.pages.filter(page => page.published);
  const page = pages.find(page => page.path === input.path);
  const options = { head: input.page, href: input.href };
  const imageUrl = (image: LibraryImage) => input.imageUrl ? input.imageUrl(image.original) : image.original;
  const itemFor = (image: LibraryImage) => input.media.find(item => String(item.id) === image.id)!;
  const collectionLibrary = (collection: string, category?: string): Library => ({ ...library, images: library.images.filter(image => {
    const item = itemFor(image);
    return item.collection === collection && (category === undefined || item.category === category);
  }) });
  const checked = (value: Library): Library => {
    for (const image of value.images) if (!nonblank(image.title) || !nonblank(image.alt) || !nonblank(image.original)) throw new MappingError(`picture ${image.id}: missing title, alt or file path`, { reasonCode: 'invalid_value' });
    return value;
  };
  const result = (html: string, cmsPage?: CmsPage): SitePageResult => {
    if (cmsPage) {
      const title = [cmsPage.seo_title, input.site.seo_defaults?.title, cmsPage.title, site.name].find(nonblank)!;
      html = html.replace(/<title>[^<]*<\/title>/, () => `<title>${esc(title)}</title>`);
    }
    return { kind: 'page', status: 200, html: applyHeaderStyles(applyOwnLook(applyFooterStyles(html, site), input.site, site.header, input.href), site) };
  };
  try {
    if (!page) {
      // An unpublished ordinary page remains absent even if a picture has the same path.
      if (input.pages.some(page => page.path === input.path)) return { kind: 'not_found' };
      const gallery = galleryForAll(input.pages, input.media, input.path);
      if (gallery) {
        const [collection, category] = gallery.path.slice(1).split('/');
        const pictures = checked(collectionLibrary(collection, category));
        if (pictures.images.length !== galleryPictures(input.media, gallery.path).length) throw new MappingError(`${gallery.path}: invalid picture dimensions`, { reasonCode: 'missing_photo' });
        // A legacy picture named all stays in the library, but the grid owns its route.
        return result(await renderMediaAll(site, pictures, { title: heading(gallery), category, galleryPath: gallery.path }, imageUrl, image => mediaPath(itemFor(image)), options));
      }
      const image = library.images.find(image => mediaPath(itemFor(image)) === input.path);
      if (!image) return { kind: 'not_found' };
      const item = itemFor(image);
      const back = pages.find(page => page.template === 'media' && page.path === `/${item.collection}/${item.category}`)
        ?? pages.find(page => page.template === 'media' && page.path === `/${item.collection}`);
      return result(await renderMediaPiece(site, checked(collectionLibrary(item.collection!, item.category!)), { image: image.id, backLabel: back ? heading(back) : site.name, backPath: back?.path ?? '/' }, imageUrl, image => mediaPath(itemFor(image)), undefined, input.path, options));
    }
    const showPageHeader = Array.isArray(page.content) || page.content?.show_page_header !== false;
    if (page.template === 'home' && input.path === '/' && wordsOnlyHome(page)) {
      // DES-HOM-4: a Home with a words section is drawn as a story page; no pictures needed.
      const mapped = mapSections(page, library, input.media);
      const html = await renderContentStory(site, mapped.library, { ...mapped.story, show_page_header: showPageHeader }, imageUrl, document => document.original, input.path, options);
      return result(html, page);
    }
    if (page.template === 'home' && input.path === '/') {
      let doors: ReturnType<typeof homeDoors>;
      let position: DoorsPosition | undefined;
      for (const [index, section] of sectionsOf(page).entries()) {
        if (section.type !== 'slot_section' || section.layout !== 'slot_section.doorways') continue;
        try {
          const selected = homeDoors(section.content?.values, input.media, input.imageUrl ?? (path => path));
          if (selected && doors) throw new MappingError('Home: duplicate doorways selection', { reasonCode: 'invalid_value' });
          if (selected) { doors = selected; position = doorsPosition(section.settings); }
        } catch (error) {
          if (error instanceof MappingError) error.withContext({ sectionPosition: index + 1, ...(section.id != null ? { sectionId: section.id } : {}) });
          throw error;
        }
      }
      let ownPictures: ReturnType<typeof homePhotos> | undefined;
      let chosen: { label: string; href: string } | undefined;
      for (const [index, section] of sectionsOf(page).entries()) {
        try {
          if (section.type !== 'slot_section' || !pictureFirstDraws.rendering.homeLayouts.includes(section.layout)) throw new MappingError(`Home unsupported type/layout ${section.type} ${section.layout}`, { reasonCode: 'unsupported_section' });
          const values = section.content?.values;
          if (!values || typeof values !== 'object') throw new MappingError('Home invalid slot values', { reasonCode: 'invalid_value' });
          if (!doors && !ownPictures && section.layout === 'slot_section.gallery_strip' && Array.isArray(values.photos) && values.photos.length) {
            ownPictures = homePhotos(values.photos, input.media, `Home section ${index + 1} (${section.id ?? section.layout})`, input.imageUrl ?? (path => path));
          }
          if (!chosen) chosen = Object.values(values).find((value: any) => value && nonblank(value.label) && sitePath(value.href)) as typeof chosen;
        } catch (error) {
          if (error instanceof MappingError) error.withContext({ sectionPosition: index + 1, ...(section.id != null ? { sectionId: section.id } : {}) });
          throw error;
        }
      }
      if (doors) return result(renderDoorways(site, doors, options, position), page);
      const fallback = homeFallback(pages);
      if (!chosen && !fallback) throw new MappingError('Home has no usable link or top-level media page', { reasonCode: 'unsafe_link' });
      const link = { homeLinkLabel: chosen?.label ?? 'See the work', homeLinkPath: chosen?.href ?? fallback!.path };
      if (ownPictures) return result(await renderHome(site, library, { ownPictures, ...link }, imageUrl, options), page);
      const ids = featuredPieces(input.media, library);
      if (!ids.length) throw new MappingError('Home has no available gallery pictures', { reasonCode: 'no_pictures' });
      checked({ ...library, images: library.images.filter(image => ids.includes(image.id)) });
      return result(await renderHome(site, library, { featuredPieces: ids, ...link }, imageUrl, options), page);
    }
    if (page.template === 'media') {
      const header = (page.content as { page_header?: { intro?: string; links?: MediaHeaderLink[] } })?.page_header;
      const children = galleryChildren(pages, page);
      if (children.length) {
        const categories = children.map(child => {
          const parts = child.path.slice(1).split('/');
          const image = collectionLibrary(parts[0], parts.at(-1)).images[0];
          if (image) checked({ ...library, images: [image] });
          else if (input.media.some(item => item.media_type === 'image' && item.media_role === 'media_image' && item.collection === parts[0] && item.category === parts.at(-1) && nonblank(item.slug))) throw new MappingError(`${child.path}: invalid cover picture dimensions`, { reasonCode: 'missing_photo' });
          const name = menuLabel(child);
          if (!nonblank(name)) throw new MappingError(`${child.path}: missing cover label/title`, { reasonCode: 'missing_title' });
          return { name, path: child.path, ...(image ? { image: image.id } : {}) };
        });
        return result(await renderMediaIndex(site, library, { title: heading(page), categories, intro: header?.intro, links: header?.links, show_page_header: showPageHeader }, imageUrl, input.path, options), page);
      }
      const parts = page.path.slice(1).split('/');
      if (parts.length !== 2) throw new MappingError('media page has no gallery children or category path', { reasonCode: 'invalid_value' });
      const categoryLibrary = checked(collectionLibrary(parts[0], parts[1]));
      if (!categoryLibrary.images.length && input.media.some(item => item.media_type === 'image' && item.media_role === 'media_image' && item.collection === parts[0] && item.category === parts[1] && nonblank(item.slug))) throw new MappingError(`${page.path}: invalid picture dimensions`, { reasonCode: 'missing_photo' });
      const intro = (page.content as { page_header?: { intro?: unknown } })?.page_header?.intro;
      const opensAs = (page.content as { opens_as?: unknown })?.opens_as;
      if (opensAs !== undefined && opensAs !== 'gallery' && opensAs !== 'grid') throw new MappingError('Gallery: invalid opens_as', { reasonCode: 'invalid_value' });
      if (opensAs === 'grid' && categoryLibrary.images.length) {
        if (categoryLibrary.images.length !== galleryPictures(input.media, page.path).length) throw new MappingError(`${page.path}: invalid picture dimensions`, { reasonCode: 'missing_photo' });
        return result(renderGalleryGrid(site, categoryLibrary, { title: heading(page), show_page_header: showPageHeader, category: parts[1], links: header?.links, ...(nonblank(intro) ? { intro } : {}) }, imageUrl, image => mediaPath(itemFor(image)), input.path, options), page);
      }
      return result(await renderMediaCategory(site, categoryLibrary,  { title: heading(page), show_page_header: showPageHeader, category: parts[1], links: header?.links, ...(nonblank(intro) ? { intro } : {}) }, imageUrl, undefined, input.path, options), page);
    }
    if (page.template === 'content' || page.template === 'contact') {
      const mapped = mapSections(page, library, input.media);
      const navigation = relatedPages(pages, page);
      const split = Array.isArray(page.content) ? undefined : page.content?.picture_split;
      const html = await renderContentStory(site, mapped.library, { ...mapped.story, ...navigation, show_page_header: showPageHeader, ...(split === 'half' || split === 'picture_larger' ? { picture_split: split } : {}) }, imageUrl, document => document.original, input.path, options);
      return result(html, page);
    }
    throw new MappingError(`unsupported template ${page.template}`, { reasonCode: 'invalid_value' });
  } catch (error) {
    if (error instanceof MappingError) return { kind: 'classic', reason: `${input.path}: ${error.message}`, error: error.withContext({ pagePath: input.path }) };
    throw error;
  }
}
