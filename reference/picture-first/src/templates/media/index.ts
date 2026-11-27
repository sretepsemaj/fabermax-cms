import { readFile } from 'node:fs/promises';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../skins/picture-first/index.ts';
import { mediaIndexScript } from '../../motion/media-index.ts';
import { scrollScript } from '../../motion/scroll.ts';
import type { Library, LibraryImage } from '../../media/library.ts';
import { checkContent, defineTemplate } from '../template-contract.ts';
import { SCREENS } from '../../screens/screens.ts';

/** A category name, absolute site path, and cover's library image ID. */
export interface MediaIndexCategory { name: string; path: string; image: string }
export interface MediaIndexContent { title: string; categories: MediaIndexCategory[] }
/** category names a library category; no per-page pieces list. */
export interface MediaCategoryContent { title: string; intro?: string; category: string }

const escape = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const text = (value: unknown, field: string): string => {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`Media: invalid ${field}`);
  return value;
};

/** Render all matching pieces, or title/chrome alone for an empty category.
 * URL routing policy belongs to the caller.
 * @clause TPL-MED-2
 */
export async function renderMediaCategory(site: SkinSite, library: Library, content: MediaCategoryContent, imageUrl: (image: LibraryImage) => string, askUrl: (image: LibraryImage) => string, currentPath?: string): Promise<string> {
  const diagnostics = checkContent(mediaCategoryTemplate, content);
  if (diagnostics.length) throw new Error(diagnostics.map(d => d.message).join('; '));
  text(content.title, 'title'); text(content.category, 'category');
  if (content.intro !== undefined && typeof content.intro !== 'string') throw new Error('Media: invalid intro');
  const scenes = library.images.filter(image => image.piece !== undefined && image.category === content.category).map(image => {
    const field = `image ${image.id}`;
    text(image.id, `${field}.id`);
    text(image.title, `${field}.title`); text(image.alt, `${field}.alt`);
    for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw new Error(`Media: invalid ${field}.${key}`);
    if (!image.piece || typeof image.piece !== 'object' || Array.isArray(image.piece)) throw new Error(`Media: invalid ${field}.piece`);
    text(image.piece.medium, `${field}.medium`);
    const metadata = [image.piece.medium];
    for (const key of ['size', 'price'] as const) if (Object.hasOwn(image.piece, key)) metadata.push(text(image.piece[key], `${field}.${key}`));
    const src = text(imageUrl(image), `${field}.imageUrl`), ask = text(askUrl(image), `${field}.askUrl`);
    return `<section class="g-track"><div class="g-stage"><figure class="g-photo"><img src="${escape(src)}" alt="${escape(image.alt)}" width="${image.width}" height="${image.height}"></figure><div class="g-words"><p class="g-eyebrow">${escape(content.category)}</p><h2>${escape(image.title)}</h2>${metadata.map(value => `<p class="g-meta">${escape(value)}</p>`).join('')}<p class="g-ask"><a href="${escape(ask)}">Ask about this piece →</a></p></div></div></section>`;
  }).join('');
  const css = resolveScreenMedia(screensCss() + await readFile(pictureFirst.styles.base, 'utf8') + await readFile(pictureFirst.styles.Media, 'utf8'));
  return `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(content.title)}</title><style>${css}</style></head><body class="g-body">${pictureFirst.sharedHeader(site, currentPath)}<section class="s-title"><h1>${escape(content.title)}</h1>${content.intro === undefined ? '' : `<p>${escape(content.intro)}</p>`}</section>${scenes}${pictureFirst.sharedFooter(site)}<script>${scrollScript()}</script></body></html>`;
}

/** Render ordered covers with ordinary, unchanged site links.
 * @clause TPL-MED-3, TPL-MED-5
 */
export async function renderMediaIndex(site: SkinSite, library: Library, content: MediaIndexContent, imageUrl: (image: LibraryImage) => string, currentPath?: string): Promise<string> {
  const diagnostics = checkContent(mediaIndexTemplate, content);
  if (diagnostics.length) throw new Error(diagnostics.map(d => d.message).join('; '));
  text(content.title, 'title');
  const covers = content.categories.map((category, i) => {
    const field = `categories[${i}]`;
    if (!category || typeof category !== 'object' || Array.isArray(category)) throw new Error(`Media: invalid ${field}`);
    const name = text(category.name, `${field}.name`), path = text(category.path, `${field}.path`);
    if (!(path === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(path) && path.split('/').every(s => s !== '.' && s !== '..')))) throw new Error(`Media: invalid ${field}.path`);
    const id = text(category.image, `${field}.image`), image = library.images.find(image => image.id === id);
    if (!image) throw new Error(`Media: unknown ${field}.image ${id}`);
    text(image.alt, `${field}.image ${id}.alt`);
    for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw new Error(`Media: invalid ${field}.image ${id}.${key}`);
    const src = text(imageUrl(image), `${field}.image ${id}.imageUrl`);
    return `<a class="m-cover" href="${escape(path)}" aria-label="${escape(name)}"><img src="${escape(src)}" width="${image.width}" height="${image.height}" alt="${escape(image.alt)}"><span class="m-name">${escape(name)}</span></a>`;
  }).join('');
  const css = resolveScreenMedia(screensCss() + await readFile(pictureFirst.styles.base, 'utf8') + await readFile(pictureFirst.styles.Media, 'utf8'));
  return `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(content.title)}</title><style>${css}</style></head><body class="g-body">${pictureFirst.sharedHeader(site, currentPath)}<section class="s-title"><h1>${escape(content.title)}</h1></section><main class="m-index">${covers}</main>${pictureFirst.sharedFooter(site)}<script>${mediaIndexScript()}</script></body></html>`;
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
 * @clause TPL-MED-2
 */
export const mediaCategoryTemplate = defineTemplate({
  name: 'Media', view: 'category', driver: 'scroll', allowsGrid: false,
  slots: { title: { type: 'string', required: true }, intro: { type: 'string', required: false }, category: { type: 'string', required: true } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-media-category'])),
});
