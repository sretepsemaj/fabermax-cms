import { sharedHeader } from '../../parts/header/index.ts';
import { sharedFooter } from '../../parts/footer/index.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import { inlineHtml } from '../content/text.ts';
import { headerIntro, headerLinks, type MediaHeaderLink } from './header.ts';
import { hiddenTitleStyles } from '../title.ts';
import { viewSwitchStyles } from '../../parts/header/view-switch.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { mediaIndexScript } from '../../motion/media-index.ts';
import { galleryScrollScript } from '../../motion/scroll.ts';
import galleryCss from '../../style/Gallery.css.ts';
import type { Library, LibraryImage } from '../../read/library.ts';
import { checkContent, defineTemplate } from '../template-contract.ts';
import { SCREENS } from '../../screens/screens.ts';

/**
 * Portable picture page inputs.
 * @clause DES-PCE-1
 */
export interface MediaPieceContent { image: string; backLabel: string; backPath: string }

function selectedPiece(library: Library, id: string): LibraryImage {
  text(id, 'image');
  const image = library.images.find(image => image.id === id);
  if (!image) throw new Error(`Media: unknown image ${id}`);
  if (!image.piece || typeof image.piece !== 'object' || Array.isArray(image.piece)) throw new Error(`Media: invalid image ${id}.piece`);
  return image;
}

/**
 * Same-category navigation, without wrapping.
 * @clause DES-PCE-2
 */
export function pieceNeighbours(library: Library, id: string): { previous?: LibraryImage; next?: LibraryImage } {
  const image = selectedPiece(library, id);
  const images = library.images.filter(value => value.category === image.category && value.piece !== undefined);
  const index = images.indexOf(image);
  return { ...(index > 0 ? { previous: images[index - 1] } : {}), ...(index + 1 < images.length ? { next: images[index + 1] } : {}) };
}

// Remove only the obsolete enquiry rule locally; unrelated documents retain base bytes.
const withoutEnquiry = (css: string) => css.replace('.g-ask { margin: 0.5rem 0 0; font-size: 0.8125rem; letter-spacing: 0.08em; text-transform: uppercase; }\n', '');

/** askUrl is an ignored optional positional compatibility slot; never invoked.
 * @clause DES-PCE-1, DES-PCE-2, DES-PCE-3, DES-PRT-2
 */
export async function renderMediaPiece(site: SkinSite, library: Library, content: MediaPieceContent, imageUrl: (image: LibraryImage) => string, pieceUrl: (image: LibraryImage) => string, askUrl?: (image: LibraryImage) => string, currentPath?: string, options?: PageOptions): Promise<string> {
  const diagnostics = checkContent(mediaPieceTemplate, content);
  if (diagnostics.length) throw new Error(diagnostics.map(d => d.message).join('; '));
  text(content.image, 'image'); text(content.backLabel, 'backLabel');
  const path = text(content.backPath, 'backPath');
  if (!(path === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(path) && path.split('/').every(s => s !== '.' && s !== '..')))) throw new Error('Media: invalid backPath');
  const image = selectedPiece(library, content.image), field = `image ${image.id}`;
  text(image.id, `${field}.id`); text(image.title, `${field}.title`); text(image.alt, `${field}.alt`);
  for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw new Error(`Media: invalid ${field}.${key}`);
  const src = text(imageUrl(image), `${field}.imageUrl`);
  const { previous, next } = pieceNeighbours(library, image.id);
  const link = (value: LibraryImage | undefined, label: string) => value ? `<a href="${escape(text(pieceUrl(value), `image ${value.id}.pieceUrl`))}">${label}</a>` : '';
  const details = [image.piece!.size, image.piece!.medium, image.piece!.price, image.piece!.description].filter((value): value is string => typeof value === 'string' && value.trim().length > 0);
  const css = resolveScreenMedia(screensCss() + withoutEnquiry(pictureFirst.styles.base) + pictureFirst.styles.Piece);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(image.title)} — ${escape(site.name)}</title><style>${css}</style></head><body class="g-body">${sharedHeader(site, currentPath)}<main class="p-piece"><figure class="p-photo"><img src="${escape(src)}" alt="${escape(image.alt)}" width="${image.width}" height="${image.height}"></figure><div class="p-words"><h1>${escape(image.title)}</h1>${details.map(value => `<p>${escape(value)}</p>`).join('')}<nav>${link(previous, '← Previous')} ${link(next, 'Next →')}</nav><p><a href="${escape(path)}">Back to ${escape(content.backLabel)}</a></p></div></main>${sharedFooter(site)}</body></html>`, options);
}

/** @clause DES-PCE-1 */
export const mediaPieceTemplate = defineTemplate({
  name: 'Media', view: 'piece', driver: 'scroll', allowsGrid: false,
  slots: { image: { type: 'string', required: true }, backLabel: { type: 'string', required: true }, backPath: { type: 'string', required: true } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-media-piece'])),
});

/**
 * A category name, absolute site path, and optional cover's library image ID.
 * @clause DES-GAL-1
 */
export interface MediaIndexCategory { name: string; path: string; image?: string }
/** @clause DES-GAL-2, DES-TTL-1 */
export interface MediaIndexContent { title: string; intro?: string; links?: MediaHeaderLink[]; categories: MediaIndexCategory[]; show_page_header?: boolean }
/**
 * category names a library category; no per-page pieces list.
 * @clause DES-GAL-2, DES-TTL-1
 */
export interface MediaCategoryContent { title: string; intro?: string; links?: MediaHeaderLink[]; category: string; show_page_header?: boolean }

const escape = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const text = (value: unknown, field: string): string => {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`Media: invalid ${field}`);
  return value;
};

/** Render all matching pieces, or title/chrome alone for an empty category.
 * URL routing policy belongs to the caller. askUrl is an ignored optional legacy slot.
 * @clause DES-GAL-1, DES-GAL-2, DES-GAL-4, DES-LNK-1, DES-MOT-1, DES-PCE-2, DES-PRT-2, DES-TPL-1, DES-TPL-2, DES-TPL-5, DES-TTL-1
 */
export async function renderMediaCategory(site: SkinSite, library: Library, content: MediaCategoryContent, imageUrl: (image: LibraryImage) => string, askUrl?: (image: LibraryImage) => string, currentPath?: string, options?: PageOptions): Promise<string> {
  const diagnostics = checkContent(mediaCategoryTemplate, content);
  if (diagnostics.length) throw new Error(diagnostics.map(d => d.message).join('; '));
  text(content.title, 'title'); text(content.category, 'category');
  if (content.intro !== undefined && typeof content.intro !== 'string') throw new Error('Media: invalid intro');
  const links = headerLinks(content.links);
  const scenes = library.images.filter(image => image.piece !== undefined && image.category === content.category).map(image => {
    const field = `image ${image.id}`;
    text(image.id, `${field}.id`);
    text(image.title, `${field}.title`); text(image.alt, `${field}.alt`);
    for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw new Error(`Media: invalid ${field}.${key}`);
    if (!image.piece || typeof image.piece !== 'object' || Array.isArray(image.piece)) throw new Error(`Media: invalid ${field}.piece`);
    const metadata = [image.piece.medium, image.piece.size, image.piece.price]
      .filter((value): value is string => typeof value === 'string' && value.trim().length > 0);
    const src = text(imageUrl(image), `${field}.imageUrl`);
    return `<section data-gallery-layer class="g-stage"><figure class="g-photo"><img src="${escape(src)}" alt="${escape(image.alt)}" width="${image.width}" height="${image.height}"></figure><div class="g-words"><p class="g-eyebrow">${escape(image.categoryLabel ?? content.category)}</p><h2>${escape(image.title)}</h2>${metadata.map(value => `<p class="g-meta">${escape(value)}</p>`).join('')}</div></section>`;
  }).join('');
  const titleOff = content.show_page_header === false;
  const switchPath = scenes && currentPath && /^\/(?:[A-Za-z0-9_~.\-]+)\/(?:[A-Za-z0-9_~.\-]+)\/?$/.test(currentPath) && currentPath.split('/').every(part => part !== '.' && part !== '..') ? `${currentPath.replace(/\/$/, '')}/all` : undefined;
  const css = resolveScreenMedia(screensCss() + withoutEnquiry(pictureFirst.styles.base) + galleryCss + (titleOff ? hiddenTitleStyles : '') + (switchPath ? viewSwitchStyles : ''));
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(content.title)}</title><style>${css}</style></head><body class="g-body">${sharedHeader(site, currentPath, switchPath ? { href: switchPath, all: true } : undefined)}<section class="s-title${titleOff && !content.intro?.trim() && !links ? ' s-title-empty' : ''}"><h1${titleOff ? ' class="s-hidden"' : ''}>${escape(content.title)}</h1>${content.intro === undefined || (titleOff && !content.intro.trim()) ? '' : `<p>${inlineHtml(content.intro)}</p>`}${links}</section>${scenes ? `<main data-gallery-track><div data-gallery-stage>${scenes}</div></main>` : '<main></main>'}${sharedFooter(site)}${scenes ? `<script>${galleryScrollScript()}</script>` : ''}</body></html>`, options);
}

/** Render ordered covers with ordinary, unchanged site links.
 * @clause DES-GAL-1, DES-GAL-2, DES-PRT-2, DES-TPL-1, DES-TTL-1
 */
export async function renderMediaIndex(site: SkinSite, library: Library, content: MediaIndexContent, imageUrl: (image: LibraryImage) => string, currentPath?: string, options?: PageOptions): Promise<string> {
  const diagnostics = checkContent(mediaIndexTemplate, content);
  if (diagnostics.length) throw new Error(diagnostics.map(d => d.message).join('; '));
  text(content.title, 'title');
  const introduction = headerIntro(content.intro) + headerLinks(content.links);
  const covers = content.categories.map((category, i) => {
    const field = `categories[${i}]`;
    if (!category || typeof category !== 'object' || Array.isArray(category)) throw new Error(`Media: invalid ${field}`);
    const name = text(category.name, `${field}.name`), path = text(category.path, `${field}.path`);
    if (!(path === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(path) && path.split('/').every(s => s !== '.' && s !== '..')))) throw new Error(`Media: invalid ${field}.path`);
    if (category.image === undefined) return `<a class="m-empty" href="${escape(path)}" aria-label="${escape(name)}"><span class="m-name">${escape(name)}</span></a>`;
    const id = text(category.image, `${field}.image`), image = library.images.find(image => image.id === id);
    if (!image) throw new Error(`Media: unknown ${field}.image ${id}`);
    text(image.alt, `${field}.image ${id}.alt`);
    for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw new Error(`Media: invalid ${field}.image ${id}.${key}`);
    const src = text(imageUrl(image), `${field}.image ${id}.imageUrl`);
    return `<a class="m-cover" href="${escape(path)}" aria-label="${escape(name)}"><img src="${escape(src)}" width="${image.width}" height="${image.height}" alt="${escape(image.alt)}"><span class="m-name">${escape(name)}</span></a>`;
  }).join('');
  const titleOff = content.show_page_header === false;
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Media + (content.categories.some(category => category.image === undefined) ? '\n.m-empty { display: grid; align-items: center; align-self: start; min-height: 44px; min-width: 0; text-decoration: underline !important; }\n' : '') + (titleOff ? hiddenTitleStyles : ''));
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(content.title)}</title><style>${css}</style></head><body class="g-body">${sharedHeader(site, currentPath)}<section class="s-title${titleOff && !introduction ? ' s-title-empty' : ''}"><h1${titleOff ? ' class="s-hidden"' : ''}>${escape(content.title)}</h1>${introduction}</section><main class="m-index">${covers}</main>${sharedFooter(site)}<script>${mediaIndexScript()}</script></body></html>`, options);
}

/**
 * Ordered category covers.
 */
export const mediaIndexTemplate = defineTemplate({
  name: 'Media', view: 'index', driver: 'scroll', allowsGrid: true,
  slots: { title: { type: 'string', required: true }, categories: { type: 'array', required: true } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-media-index'])),
});

/**
 * Category scenes follow library order.
 */
export const mediaCategoryTemplate = defineTemplate({
  name: 'Media', view: 'category', driver: 'scroll', allowsGrid: false,
  slots: { title: { type: 'string', required: true }, intro: { type: 'string', required: false }, category: { type: 'string', required: true } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-media-category'])),
});
