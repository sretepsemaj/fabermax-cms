import { sharedHeader } from '../../parts/header/index.ts';
import { sharedFooter } from '../../parts/footer/index.ts';
import type { Library, LibraryImage } from '../../read/library.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import { viewSwitchStyles } from '../../parts/header/view-switch.ts';
import { headerLinks } from './header.ts';
import { inlineHtml } from '../content/text.ts';
import { hiddenTitleStyles } from '../title.ts';
import type { MediaCategoryContent } from './index.ts';

/** Gallery address, same single tile implementation as /all, no view switch or motion.
 * @clause DES-GAL-5, DES-PRT-2
 */
export function renderGalleryGrid(site: SkinSite, library: Library, content: MediaCategoryContent, imageUrl: (image: LibraryImage) => string, pieceUrl: (image: LibraryImage) => string, currentPath: string, options?: PageOptions): string {
  const links = headerLinks(content.links), titleOff = content.show_page_header === false;
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + mediaAllStyles + (titleOff ? hiddenTitleStyles : ''));
  const tiles = renderMediaTiles(library, content.category, imageUrl, pieceUrl);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${text(content.title)}</title><style>${css}</style></head><body class="g-body">${sharedHeader(site, currentPath)}<section class="s-title${titleOff && !content.intro?.trim() && !links ? ' s-title-empty' : ''}"><h1${titleOff ? ' class="s-hidden"' : ''}>${text(content.title)}</h1>${content.intro === undefined || (titleOff && !content.intro.trim()) ? '' : `<p>${inlineHtml(content.intro)}</p>`}${links}</section><main class="g-all">${tiles}</main>${sharedFooter(site)}</body></html>`, options);
}

const escape = (value: string) => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const text = (value: string) => { if (typeof value !== 'string' || !value.trim()) throw Error('MediaAll: missing picture value'); return escape(value); };

/** Grid-local laptop distinction: the shared laptop rule also matches a turned tablet.
 * Intrinsic image dimensions reserve space; CSS alone places every tile in library order.
 * @clause DES-GAL-3
 */
export const mediaAllStyles = `
.g-all { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem 1.5rem; align-items: start; padding: 2rem var(--gx); }
.g-all a { display: block; min-width: 0; }
.g-all img { display: block; width: 100%; height: auto; object-fit: contain; }
.g-all span { display: block; margin-top: .4rem; font-size: .8125rem; overflow-wrap: anywhere; }
.g-all a:focus-visible { outline: 2px solid currentColor; outline-offset: 4px; }
@media (--tablet) { .g-all { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (--sideways) { .g-all { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (--laptop) { .g-all { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (min-aspect-ratio: 5/4) and (min-width: 1280px) { .g-all { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
`;

/** Portable still gallery; callers supply the same isolated library and picture addresses.
 * @clause DES-GAL-5
 */
export function renderMediaTiles(library: Library, category: string, imageUrl: (image: LibraryImage) => string, pieceUrl: (image: LibraryImage) => string): string {
  const images = library.images.filter(image => image.piece !== undefined && image.category === category);
  if (!images.length) throw Error('MediaAll: empty gallery');
  return images.map((image, index) => {
    if (!image.piece || typeof image.piece !== 'object' || Array.isArray(image.piece)) throw Error('MediaAll: invalid piece');
    for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw Error(`MediaAll: invalid ${key}`);
    return `<a href="${text(pieceUrl(image))}"><img src="${text(imageUrl(image))}" alt="${text(image.alt)}" width="${image.width}" height="${image.height}"${index ? ' loading="lazy"' : ''}><span>${text(image.title)}</span></a>`;
  }).join('');
}

/** @clause DES-GAL-3, DES-GAL-4, DES-GAL-5, DES-PRT-2 */
export async function renderMediaAll(site: SkinSite, library: Library, content: { title: string; category: string; galleryPath: string }, imageUrl: (image: LibraryImage) => string, pieceUrl: (image: LibraryImage) => string, options?: PageOptions): Promise<string> {
  const tiles = renderMediaTiles(library, content.category, imageUrl, pieceUrl);
  const title = `${content.title} — all pictures | ${site.name}`;
  const description = `All pictures in ${content.title}, by ${site.name}. Select a picture to see its details.`;
  const path = `${content.galleryPath}/all`;
  const head = { ...options?.head, title, description, ogTitle: title, ogDescription: description, canonical: options?.head?.canonical ?? options?.href?.(path) ?? path, ogUrl: options?.head?.canonical ?? options?.href?.(path) ?? path };
  // The still gallery also omits enquiry CSS, without changing the shared stylesheet.
  const base = pictureFirst.styles.base.replace('.g-ask { margin: 0.5rem 0 0; font-size: 0.8125rem; letter-spacing: 0.08em; text-transform: uppercase; }\n', '');
  const css = resolveScreenMedia(screensCss() + base + viewSwitchStyles + mediaAllStyles);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(title)}</title><style>${css}</style></head><body class="g-body">${sharedHeader(site, content.galleryPath, { href: content.galleryPath, all: false })}<section class="s-title"><h1>${text(content.title)} — all pictures</h1></section><main class="g-all">${tiles}</main>${sharedFooter(site)}</body></html>`, { ...options, head });
}
