import { pageContext, type PageOptions } from '../page-head.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../skin/index.ts';
import { scrollScript } from '../../motion/scroll.ts';
import type { Library, LibraryImage, LibraryDocument } from '../../library.ts';
import { checkContent } from '../template-contract.ts';
import { contentStoryTemplate, type ContentStoryContent } from './index.ts';

import { bodyHtml, contentLink, renderTextSections, renderContentNavigation } from './text.ts';
export { safeAddress } from './text.ts';
const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const text = (v: unknown, f: string): string => { if (typeof v !== 'string' || !v.trim()) throw Error(`Content: invalid ${f}`); return v; };
const object = (v: unknown, f: string): any => { if (!v || typeof v !== 'object' || Array.isArray(v)) throw Error(`Content: invalid ${f}`); return v; };
const optional = (v: unknown, f: string): string => { if (v === undefined) return ''; if (typeof v !== 'string') throw Error(`Content: invalid ${f}`); return esc(v); };
/** Render validated story data without reading originals.
 * @clause DES-CNT-1, DES-SUB-1, DES-TPL-1, DES-TPL-3, DES-TPL-4
 */
export async function renderContentStory(site: SkinSite, library: Library, content: ContentStoryContent, imageUrl: (image: LibraryImage) => string, documentUrl: (document: LibraryDocument) => string, currentPath?: string, options?: PageOptions): Promise<string> {
  const errors = checkContent(contentStoryTemplate, content);
  if (errors.length) throw Error(errors.map(e => e.message).join('; '));
  const title = esc(text(content.title, 'title')), intro = optional(content.intro, 'intro');
  const link = contentLink(library, documentUrl);
  if (content.sections.length > 4) throw Error('Content: sections must contain zero to four pictures');
  const scenes = Array.from(content.sections).map((value, i) => {
    const f = `sections[${i}]`, s = object(value, f);
    const heading = s.heading === undefined ? '' : `<h2>${esc(text(s.heading, `${f}.heading`))}</h2>`, body = bodyHtml(text(s.body, `${f}.body`));
    const number = Object.hasOwn(s,'number'), eyebrow = Object.hasOwn(s,'eyebrow');
    if (number === eyebrow || (number && (typeof s.number !== 'number' || !Number.isFinite(s.number)))) throw Error(`Content: invalid ${f}.number/eyebrow`);
    const label = number ? String(s.number) : text(s.eyebrow, `${f}.eyebrow`);
    const id = text(s.image, `${f}.image`), image = library.images.find(im => im.id === id);
    if (!image) throw Error(`Content: missing ${f}.image ${id}`);
    text(image.alt, `${f}.image.alt`);
    for (const key of ['width','height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw Error(`Content: invalid ${f}.image.${key}`);
    const src = text(imageUrl(image), `${f}.image URL`);
    return `<section class="g-track c-track"><div class="g-stage"><figure class="g-photo"><img src="${esc(src)}" width="${image.width}" height="${image.height}" alt="${esc(image.alt)}"></figure><div class="g-words"><p class="g-eyebrow">${esc(label)}</p>${heading}<div class="c-body">${body}</div>${s.link === undefined ? '' : `<p class="g-ask">${link(s.link, `${f}.link`)}</p>`}</div></div></section>`;
  }).join('');
  const sections = renderTextSections(content.textSections, link, content.title);
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Content);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title><style>${css}</style></head><body class="g-body c-page">${pictureFirst.sharedHeader(site,currentPath)}<section class="s-title"><h1${content.navigation === undefined ? '' : ' class="s-hidden"'}>${title}</h1>${renderContentNavigation(content.navigation)}${content.intro === undefined ? '' : `<p>${intro}</p>`}</section><main><div class="c-scenes">${scenes}</div><div class="c-text-sections">${sections}</div></main>${pictureFirst.sharedFooter(site)}<script>${scrollScript()}</script></body></html>`, options);
}
