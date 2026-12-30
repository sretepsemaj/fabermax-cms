import { sharedHeader } from '../../parts/header/index.ts';
import { sharedFooter } from '../../parts/footer/index.ts';
import { renderContentNavigation } from '../../parts/menu/index.ts';
import { pageContext, type PageOptions } from '../page-head.ts';
import { hiddenTitleStyles } from '../title.ts';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../style/index.ts';
import { scrollScript } from '../../motion/scroll.ts';
import type { Library, LibraryImage, LibraryDocument } from '../../read/library.ts';
import { checkContent } from '../template-contract.ts';
import { contentStoryTemplate, type ContentStoryContent } from './index.ts';

import { wordClasses } from './words.ts';
import { inlineHtml, bodyHtml, contentLink, renderTextSections } from './text.ts';
export { safeAddress } from './text.ts';
const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const text = (v: unknown, f: string): string => { if (typeof v !== 'string' || !v.trim()) throw Error(`Content: invalid ${f}`); return v; };
const object = (v: unknown, f: string): any => { if (!v || typeof v !== 'object' || Array.isArray(v)) throw Error(`Content: invalid ${f}`); return v; };
const optional = (v: unknown, f: string): string => { if (v === undefined) return ''; if (typeof v !== 'string') throw Error(`Content: invalid ${f}`); return inlineHtml(v); };
/** Nest the height condition so the shared resolver handles only its named screens.
 */
const halfSplitStyles = `@media (height > 500px) {
${['sideways', 'laptop'].map(screen => `@media (--${screen}) {
  .c-half .c-track .g-stage { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
  .c-half .c-track .g-words { margin-inline: 0; max-width: none; }
  .c-half .g-words > * { max-width: 40rem; }
}`).join('\n')}
}`;

/** Only chosen tracks consume these column sizes. Inherited sizes preserve the page fallback.
 * @clause DES-CRD-3
 */
const sceneLookStyles = `@media (height > 500px) {
@media (--sideways) {
  .c-page { --story-photo: minmax(0, 1.4fr); --story-words: minmax(14rem, 1fr); }
  .c-page.c-half, .c-track.c-size-half { --story-photo: minmax(0, 1fr); --story-words: minmax(0, 1fr); }
  .c-track.c-size-larger { --story-photo: minmax(0, 3fr); --story-words: minmax(0, 2fr); }
  .c-track:is(.c-size-half, .c-size-larger, .c-left, .c-right) .g-stage { grid-template-columns: var(--story-photo) var(--story-words); }
  .c-track.c-right .g-stage, .c-track:is(.c-size-half, .c-size-larger):nth-of-type(even):not(.c-left) .g-stage { grid-template-columns: var(--story-words) var(--story-photo); }
  .c-track.c-right .g-photo { order: 2; }
  .c-track.c-left .g-photo { order: 0; }
  .c-track:is(.c-size-half, .c-size-larger) .g-words { margin-inline: 0; max-width: none; }
  .c-track:is(.c-size-half, .c-size-larger) .g-words > * { max-width: 40rem; }
  .c-track.c-size-larger .g-photo img { max-height: 90svh; }
}
@media (--laptop) {
  .c-page { --story-photo: minmax(0, 1.6fr); --story-words: minmax(18rem, 1fr); }
  .c-track.c-left .g-words { padding-left: 2rem; border-left: 1px solid var(--line); padding-right: 0; border-right: 0; }
  .c-track.c-right .g-words { padding-right: 2rem; border-right: 1px solid var(--line); padding-left: 0; border-left: 0; }
}
}`;

/** Render validated story data without reading originals.
 * @clause DES-CNT-1, DES-CNT-2, DES-CON-2, DES-CRD-2, DES-CRD-3, DES-CRD-4, DES-LNK-1, DES-ORD-1, DES-PRT-2, DES-SCR-1, DES-SUB-1, DES-TPL-1, DES-TPL-3, DES-TPL-4, DES-TTL-1
 */
export async function renderContentStory(site: SkinSite, library: Library, content: ContentStoryContent, imageUrl: (image: LibraryImage) => string, documentUrl: (document: LibraryDocument) => string, currentPath?: string, options?: PageOptions): Promise<string> {
  const errors = checkContent(contentStoryTemplate, content);
  if (errors.length) throw Error(errors.map(e => e.message).join('; '));
  const title = esc(text(content.title, 'title')), intro = optional(content.intro, 'intro');
  const link = contentLink(library, documentUrl);
  if (content.sections.length > 4) throw Error('Content: sections must contain zero to four pictures');
  const wordRules = new Set<string>();
  let hasSceneLook = false;
  const scenes = Array.from(content.sections).map((value, i) => {
    const f = `sections[${i}]`, s = object(value, f);
    const heading = s.heading === undefined ? '' : `<h2>${esc(text(s.heading, `${f}.heading`))}</h2>`, body = bodyHtml(s.body === '' && s.heading === undefined ? '' : text(s.body, `${f}.body`));
    const number = Object.hasOwn(s,'number'), eyebrow = Object.hasOwn(s,'eyebrow');
    if (number === eyebrow || (number && (typeof s.number !== 'number' || !Number.isFinite(s.number)))) throw Error(`Content: invalid ${f}.number/eyebrow`);
    const label = number ? String(s.number) : text(s.eyebrow, `${f}.eyebrow`);
    const id = text(s.image, `${f}.image`), image = library.images.find(im => im.id === id);
    if (!image) throw Error(`Content: missing ${f}.image ${id}`);
    text(image.alt, `${f}.image.alt`);
    for (const key of ['width','height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw Error(`Content: invalid ${f}.image.${key}`);
    const src = text(imageUrl(image), `${f}.image URL`);
    const size = s.picture_size === 'half' || s.picture_size === 'larger' ? ` c-size-${s.picture_size}` : '';
    const side = s.picture_side === 'left' || s.picture_side === 'right' ? ` c-${s.picture_side}` : '';
    if (size || side) hasSceneLook = true;
    return `<section class="g-track c-track${size}${side}${wordClasses(s, wordRules)}"><div class="g-stage"><figure class="g-photo"><img src="${esc(src)}" width="${image.width}" height="${image.height}" alt="${esc(image.alt)}"></figure><div class="g-words"><p class="g-eyebrow">${esc(label)}</p>${heading}<div class="c-body">${body}</div>${s.link === undefined ? '' : `<p class="g-ask">${link(s.link, `${f}.link`)}</p>`}</div></div></section>`;
  });
  const photo = (id: string) => {
    const image = library.images.find(im => im.id === id);
    if (!image) throw Error(`Content: missing contact image ${id}`);
    return { image, src: imageUrl(image) };
  };
  const sections = (content.textSections ?? []).map(s => renderTextSections([s], link, content.title, photo));
  let main = `<div class="c-scenes">${scenes.join('')}</div><div class="c-text-sections">${sections.join('')}</div>`;
  if (content.order !== undefined) {
    if (!Array.isArray(content.order) || content.order.length !== scenes.length + sections.length) throw Error('Content: invalid section order');
    const next = { picture: 0, text: 0 };
    const groups: { kind: 'picture' | 'text'; html: string }[] = [];
    for (const entry of content.order) {
      if (!entry || !['picture', 'text'].includes(entry.kind) || !Number.isInteger(entry.index) || entry.index !== next[entry.kind]++) throw Error('Content: invalid section order entry');
      const html = (entry.kind === 'picture' ? scenes : sections)[entry.index];
      if (html === undefined) throw Error('Content: missing section order entry');
      if (!html) continue;
      const last = groups.at(-1);
      if (last?.kind === entry.kind) last.html += html;
      else groups.push({ kind: entry.kind, html });
    }
    main = groups.map(g => `<div class="${g.kind === 'picture' ? 'c-scenes' : 'c-text-sections'}">${g.html}</div>`).join('');
  }
  const titleOff = content.show_page_header === false;
  const emptyTitle = titleOff && !content.navigation?.length && !content.intro?.trim();
  const half = content.picture_split === 'half';
  const css = resolveScreenMedia(screensCss() + pictureFirst.styles.base + pictureFirst.styles.Content + (titleOff ? hiddenTitleStyles : '') + (half ? halfSplitStyles : '') + (hasSceneLook ? sceneLookStyles : '') + [...wordRules].join('\n'));
  return pageContext(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title><style>${css}</style></head><body class="g-body c-page${half ? ' c-half' : ''}">${sharedHeader(site,currentPath)}<section class="s-title${emptyTitle ? ' s-title-empty' : ''}"><h1${titleOff || content.navigation !== undefined ? ' class="s-hidden"' : ''}>${title}</h1>${renderContentNavigation(content.navigation)}${content.intro === undefined || (titleOff && !content.intro.trim()) ? '' : `<p>${intro}</p>`}</section><main>${main}</main>${sharedFooter(site)}<script>${scrollScript()}</script></body></html>`, options);
}
