import { sharedHeader } from '../../parts/header/index.ts';
import { sharedFooter } from '../../parts/footer/index.ts';
import { renderContentNavigation } from '../../parts/menu/index.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { scrollScript } from '../../motion/scroll.ts';
import type { Library, LibraryImage } from '../../read/library.ts';
import { checkContent } from '../template-contract.ts';
import { contentContactTemplate, type ContentContactContent } from './index.ts';
import { inlineHtml, safeAddress, contentLink, renderTextSections } from './text.ts';

const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const text = (v: unknown, field: string): string => {
  if (typeof v !== 'string' || !v.trim()) throw Error(`Content: invalid ${field}`);
  return v;
};
/** One library image and ordered static contact details.
 * @clause DES-CNT-1, DES-LNK-1, DES-PRT-2, DES-SUB-1, DES-TPL-1, DES-TPL-3
 */
export async function renderContentContact(site: SkinSite, library: Library, content: ContentContactContent, imageUrl: (image: LibraryImage) => string, currentPath?: string, options?: PageOptions): Promise<string> {
  const errors = checkContent(contentContactTemplate, content);
  if (errors.length) throw Error(errors.map(e => e.message).join('; '));
  const title = esc(text(content.title, 'title'));
  if (content.intro !== undefined && typeof content.intro !== 'string') throw Error('Content: invalid intro');
  const id = text(content.image, 'image'), image = library.images.find(i => i.id === id);
  if (!image) throw Error(`Content: missing image ${id}`);
  text(image.alt, 'image.alt');
  for (const key of ['width', 'height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw Error(`Content: invalid image.${key}`);
  const email = text(content.emailLink, 'emailLink');
  if (!/^mailto:[^?]+(?:\?.*)?$/i.test(email) || !safeAddress(email)) throw Error('Content: invalid emailLink mailto URI');
  const details = Array.from(content.details).map((d, i) => {
    const field = `details[${i}]`;
    if (!d || typeof d !== 'object' || Array.isArray(d)) throw Error(`Content: invalid ${field}`);
    return `<dt>${esc(text(d.label, `${field}.label`))}</dt><dd>${inlineHtml(text(d.text, `${field}.text`))}</dd>`;
  }).join('');
  const sections = renderTextSections(content.textSections, contentLink(library, document => document.original), content.title, id => {
    const image = library.images.find(im => im.id === id);
    if (!image) throw Error(`Content: missing contact image ${id}`);
    return { image, src: imageUrl(image) };
  });
  const src = esc(text(imageUrl(image), 'image URL'));
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Content);
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title><style>${css}</style></head><body class="g-body c-page c-contact-page">${sharedHeader(site,currentPath)}<section class="s-title"><h1${content.navigation === undefined ? '' : ' class="s-hidden"'}>${title}</h1>${renderContentNavigation(content.navigation)}${content.intro === undefined ? '' : `<p>${inlineHtml(content.intro)}</p>`}</section><main><div class="c-scenes"><section class="g-track c-track"><div class="g-stage"><figure class="g-photo"><img src="${src}" width="${image.width}" height="${image.height}" alt="${esc(image.alt)}"></figure><div class="g-words"><dl class="c-details">${details}</dl><p class="g-ask"><a href="${esc(email)}">Email →</a></p></div></div></section></div>${content.textSections === undefined ? '' : `<div class="c-text-sections">${sections}</div>`}</main>${sharedFooter(site)}<script>${scrollScript()}</script></body></html>`, options);
}
