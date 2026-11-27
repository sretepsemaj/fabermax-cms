import { readFile } from 'node:fs/promises';
import { screensCss } from '../../screens/screens.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { pictureFirst, type SkinSite } from '../../skins/picture-first/index.ts';
import { scrollScript } from '../../motion/scroll.ts';
import { libraryDocument, type Library, type LibraryImage, type LibraryDocument } from '../../media/library.ts';
import { checkContent } from '../template-contract.ts';
import { contentStoryTemplate, type ContentStoryContent } from './index.ts';

export const safeAddress = (s: string): boolean => {
  if (/[\s\x00-\x1f\x7f\\]/.test(s)) return false;
  if (/^https?:\/\//i.test(s)) { try { return !!new URL(s).hostname; } catch { return false; } }
  return /^(?:mailto:[^:]+|tel:[+\d][\d().+-]*)$/i.test(s);
};
const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const text = (v: unknown, f: string): string => { if (typeof v !== 'string' || !v.trim()) throw Error(`Content: invalid ${f}`); return v; };
const object = (v: unknown, f: string): any => { if (!v || typeof v !== 'object' || Array.isArray(v)) throw Error(`Content: invalid ${f}`); return v; };
const optional = (v: unknown, f: string): string => { if (v === undefined) return ''; if (typeof v !== 'string') throw Error(`Content: invalid ${f}`); return esc(v); };
/** Render validated story data without reading originals.
 * @clause TPL-CNT-1, TPL-CNT-3
 */
export async function renderContentStory(site: SkinSite, library: Library, content: ContentStoryContent, imageUrl: (image: LibraryImage) => string, documentUrl: (document: LibraryDocument) => string, currentPath?: string): Promise<string> {
  const errors = checkContent(contentStoryTemplate, content);
  if (errors.length) throw Error(errors.map(e => e.message).join('; '));
  const title = esc(text(content.title, 'title')), intro = optional(content.intro, 'intro');
  const link = (value: unknown, f: string): string => {
    const l = object(value, f), label = text(l.label, `${f}.label`);
    const keys = ['path','address','document'].filter(k => Object.hasOwn(l,k));
    if (keys.length !== 1) throw Error(`Content: invalid ${f} destination union`);
    const key = keys[0]; let url = text(l[key], `${f}.${key}`);
    if (key === 'path' && !(url === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(url) && url.split('/').every(s => s !== '.' && s !== '..')))) throw Error(`Content: invalid ${f}.path`);
    if (key === 'address' && !safeAddress(url)) throw Error(`Content: invalid ${f}.address`);
    if (key === 'document') { const doc = libraryDocument(library, url); if (!doc) throw Error(`Content: missing ${f}.document ${url}`); url = text(documentUrl(doc), `${f}.document ${doc.id} URL`); }
    return `<a href="${esc(url)}">${esc(label)}</a>`;
  };
  if (content.sections.length !== 3 && content.sections.length !== 4) throw Error('Content: sections must contain three or four pictures');
  const scenes = Array.from(content.sections).map((value, i) => {
    const f = `sections[${i}]`, s = object(value, f);
    const heading = esc(text(s.heading, `${f}.heading`)), body = esc(text(s.body, `${f}.body`));
    const number = Object.hasOwn(s,'number'), eyebrow = Object.hasOwn(s,'eyebrow');
    if (number === eyebrow || (number && (typeof s.number !== 'number' || !Number.isFinite(s.number)))) throw Error(`Content: invalid ${f}.number/eyebrow`);
    const label = number ? String(s.number) : text(s.eyebrow, `${f}.eyebrow`);
    const id = text(s.image, `${f}.image`), image = library.images.find(im => im.id === id);
    if (!image) throw Error(`Content: missing ${f}.image ${id}`);
    text(image.alt, `${f}.image.alt`);
    for (const key of ['width','height'] as const) if (!Number.isInteger(image[key]) || image[key] <= 0) throw Error(`Content: invalid ${f}.image.${key}`);
    const src = text(imageUrl(image), `${f}.image URL`);
    return `<section class="g-track c-track"><div class="g-stage"><figure class="g-photo"><img src="${esc(src)}" width="${image.width}" height="${image.height}" alt="${esc(image.alt)}"></figure><div class="g-words"><p class="g-eyebrow">${esc(label)}</p><h2>${heading}</h2><div class="c-body">${body}</div>${s.link === undefined ? '' : `<p class="g-ask">${link(s.link, `${f}.link`)}</p>`}</div></div></section>`;
  }).join('');
  const sections = Array.from(content.textSections ?? []).map((value, i) => {
    const f = `textSections[${i}]`, s = object(value, f); let body: string;
    if (s.kind === 'text') body = `${s.heading === undefined ? '' : `<h2>${esc(text(s.heading, `${f}.heading`))}</h2>`}<div class="c-text-body">${esc(text(s.body, `${f}.body`))}</div>`;
    else if (s.kind === 'questions') { if (!Array.isArray(s.questions)) throw Error(`Content: invalid ${f}.questions`); body = `<dl>${Array.from(s.questions).map((v: unknown, j: number) => { const qf = `${f}.questions[${j}]`, q = object(v,qf); return `<dt>${esc(text(q.question,`${qf}.question`))}</dt><dd class="c-answer">${esc(text(q.answer,`${qf}.answer`))}</dd>`; }).join('')}</dl>`; }
    else if (s.kind === 'links') { if (!Array.isArray(s.links)) throw Error(`Content: invalid ${f}.links`); body = `<h2>${esc(text(s.title,`${f}.title`))}</h2>${s.intro === undefined ? '' : `<p>${optional(s.intro,`${f}.intro`)}</p>`}<ul>${Array.from(s.links).map((l: unknown,j: number) => `<li>${link(l,`${f}.links[${j}]`)}</li>`).join('')}</ul>`; }
    else throw Error(`Content: invalid ${f}.kind`);
    return `<section class="c-text-section" data-kind="${s.kind}">${body}</section>`;
  }).join('');
  const css = resolveScreenMedia(screensCss() + await readFile(pictureFirst.styles.base,'utf8') + await readFile(pictureFirst.styles.Content,'utf8'));
  return `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title><style>${css}</style></head><body class="g-body c-page">${pictureFirst.sharedHeader(site,currentPath)}<section class="s-title"><h1>${title}</h1>${content.intro === undefined ? '' : `<p>${intro}</p>`}</section><main><div class="c-scenes">${scenes}</div><div class="c-text-sections">${sections}</div></main>${pictureFirst.sharedFooter(site)}<script>${scrollScript()}</script></body></html>`;
}
