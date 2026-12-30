import { homeHeader } from '../../parts/header/index.ts';
import { sharedFooter, homeRowSpace } from '../../parts/footer/index.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import { defineTemplate, checkContent } from '../template-contract.ts';
import { SCREENS, screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { clockScript } from '../../motion/clock.ts';
import { renderOwnHome, type OwnHomeContent } from './own.ts';
import type { Library, LibraryImage } from '../../read/library.ts';

export const homeTemplate = defineTemplate({
  name: 'Home', view: null, driver: 'clock', allowsGrid: false,
  slots: { featuredPieces: { type: 'array', required: true }, homeLinkLabel: { type: 'string', required: true }, homeLinkPath: { type: 'string', required: true } },
  layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-home'])),
});
export interface HomeContent {
  featuredPieces: readonly string[];
  homeLinkLabel: string;
  homeLinkPath: string;
}
const escape = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const fail = (field: string): never => { throw new Error(`Home: invalid ${field}`); };

/** Render a standalone document; the caller owns image URL routing.
 * @clause DES-FTR-3, DES-HOM-1, DES-MOT-1, DES-ORG-2, DES-PRT-2, DES-TPL-1, DES-TPL-5
 */
export async function renderHome(site: SkinSite, library: Library, content: HomeContent | OwnHomeContent, imageUrl: (image: LibraryImage) => string, options?: PageOptions): Promise<string> {
  if ('ownPictures' in content) return renderOwnHome(site, content, options);
  const diagnostics = checkContent(homeTemplate, content);
  if (diagnostics.length) throw new Error(diagnostics.map(d => d.message).join('; '));
  for (const key of Reflect.ownKeys(content)) if (typeof key !== 'string' || !Object.hasOwn(homeTemplate.slots, key)) fail(String(key));
  if (!content.homeLinkLabel.trim()) fail('homeLinkLabel');
  const path = content.homeLinkPath;
  if (!/^\/(?:[A-Za-z0-9._~-]+(?:\/[A-Za-z0-9._~-]+)*\/?)?$/.test(path) || /[\s]/.test(path) || path.split('/').some(s => s === '.' || s === '..')) fail('homeLinkPath');
  if (content.featuredPieces.length < 1 || content.featuredPieces.length > 6) fail('featuredPieces');
  const slides = Array.from(content.featuredPieces, (id, i) => {
    const field = `featuredPieces[${i}]`;
    if (typeof id !== 'string' || !id.trim()) fail(field);
    const image = library.images.find(image => image.id === id);
    if (!image || !image.piece) return fail(field + '.piece');
    for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) fail(field + '.' + key);
    if (typeof image.alt !== 'string' || !image.alt.trim()) fail(field + '.alt');
    const src = imageUrl(image);
    if (typeof src !== 'string' || !src.trim()) fail(field + '.url');
    return { src, alt: image.alt, category: image.categoryLabel ?? image.category, title: image.title, width: image.width, height: image.height };
  });
  const first = slides[0];
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Home);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(site.name)}</title><style>${css}</style></head><body class="g-body"><div class="h-page">${homeHeader(site)}<section class="g-stage h-stage" data-slides="${escape(JSON.stringify(slides))}"><div class="h-pictures">${[0,1].map(i => `<figure class="g-photo h-picture${i ? ' h-second' : ''}"><img src="${escape(first.src)}" alt="${escape(first.alt)}" width="${first.width}" height="${first.height}"></figure>`).join('')}</div><div class="g-words"><p class="g-eyebrow">${escape(first.category)}</p><h2>${escape(first.title)}</h2><p class="g-ask"><a href="${escape(path)}">${escape(content.homeLinkLabel)}</a></p><div class="h-dots" aria-hidden="true">${slides.map((_, i) => `<i${i === 0 ? ' class="on"' : ''}></i>`).join('')}</div></div></section>${homeRowSpace(site)}</div>${sharedFooter(site)}<script>${clockScript()}</script></body></html>`, options);
}
