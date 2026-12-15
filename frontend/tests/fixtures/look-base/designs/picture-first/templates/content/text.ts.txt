import type { Library, LibraryImage } from '../../library.ts';
import type { TextSection, ContentNavigation } from './index.ts';

const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const text = (v: unknown, f: string): string => { if (typeof v !== 'string' || !v.trim()) throw Error(`Content: invalid ${f}`); return v; };
const object = (v: unknown, f: string): any => { if (!v || typeof v !== 'object' || Array.isArray(v)) throw Error(`Content: invalid ${f}`); return v; };
const optional = (v: unknown, f: string): string => { if (v === undefined) return ''; if (typeof v !== 'string') throw Error(`Content: invalid ${f}`); return inlineHtml(v); };

/** The only prose syntax: a whole link, otherwise literal escaped words.
 * Site paths remain unprefixed here; pageContext applies the page callback once.
 * @clause DES-LNK-1
 */
export function inlineHtml(value: string): string {
  let result = '', cursor = 0;
  for (const match of value.matchAll(/\[[^\]]*\](?:\([^)\r\n]*\))?/g)) {
    result += esc(value.slice(cursor, match.index));
    const token = /^\[([^\[\]]+)\]\(([^()]*)\)$/.exec(match[0]);
    result += token && inlineAddress(token[2])
      ? `<a href="${esc(token[2])}">${esc(token[1])}</a>` : esc(match[0]);
    cursor = match.index! + match[0].length;
  }
  return result + esc(value.slice(cursor));
}

export const sitePath = (url: string): boolean => url === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(url) && url.split('/').every(s => s !== '.' && s !== '..'));

/**
 * Blank-line bodies retain every part exactly; single-part bodies retain legacy markup.
 * @clause DES-CNT-2, DES-LNK-1, DES-TPL-3
 */
export function bodyHtml(value: string): string {
  const parts = value.split(/((?:\r?\n)[\t ]*(?:\r?\n))/);
  const paragraph = (part: string): string => {
    const year = /^(\d{4}(?:\s*[-–]\s*\d{4})?)(\s+)(.*)$/s.exec(part);
    return year ? `<p class="c-year-row"><span class="c-year">${esc(year[1])}</span><span class="c-year-rest">${esc(year[2])}${inlineHtml(year[3])}</span></p>` : `<p>${inlineHtml(part)}</p>`;
  };
  if (parts.length === 1 && !/^(\d{4}(?:\s*[-–]\s*\d{4})?)\s+(.*)$/s.test(value)) return inlineHtml(value);
  // Keep the original paragraph separators too: textContent remains exact prose.
  return parts.map((part, i) => i % 2 ? esc(part) : paragraph(part)).join('');
}

/**
 * Escaped title-local navigation; pageContext transforms its hrefs.
 * @clause DES-SUB-1
 */
export function renderContentNavigation(entries: ContentNavigation[] | undefined): string {
  if (entries === undefined) return '';
  if (!Array.isArray(entries)) throw Error('Content: invalid navigation');
  return `<nav class="c-navigation" aria-label="Related pages">${entries.map((value, i) => {
    const entry = object(value, `navigation[${i}]`);
    if (typeof entry.current !== 'boolean') throw Error('Content: invalid navigation.current');
    return `<a href="${esc(text(entry.path, 'navigation.path'))}"${entry.current ? ' aria-current="page"' : ''}>${esc(text(entry.label, 'navigation.label'))}</a>`;
  }).join('')}</nav>`;
}

export const safeAddress = (s: string): boolean => {
  if (/[\s\x00-\x1f\x7f\\]/.test(s)) return false;
  if (/^https?:\/\/[^/]/i.test(s)) { try { const url = new URL(s); return !!url.hostname && !url.username && !url.password; } catch { return false; } }
  return /^(?:mailto:[^:]+|tel:[+\d][\d().+-]*)$/i.test(s);
};

const mailbox = /^mailto:[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/i;
/** Contact links need a real mailbox or telephone destination, not just a safe scheme. */
export function contactAddress(kind: 'email' | 'phone', address: string): boolean {
  return safeAddress(address) && (kind === 'email' ? mailbox : /^tel:\+?\d[\d().-]*$/i).test(address);
}

/**
 * Prose accepts only actual mailboxes/numbers, not the legacy address union.
 * @clause DES-LNK-1
 */
export function inlineAddress(address: string): boolean {
  return sitePath(address) || (/^https?:/i.test(address) && safeAddress(address)) || contactAddress('email', address) || contactAddress('phone', address);
}

/** Validate original destinations before escaping callback results. */
export function contentLink(library: Library, documentUrl: (document: NonNullable<Library['documents']>[number]) => string): (value: unknown, field: string) => string {
  return (value, f) => {
    const l = object(value, f), label = text(l.label, `${f}.label`);
    const keys = ['path','address','document'].filter(k => Object.hasOwn(l,k));
    if (keys.length !== 1) throw Error(`Content: invalid ${f} destination union`);
    const key = keys[0]; let url = text(l[key], `${f}.${key}`);
    if (key === 'path' && !sitePath(url)) throw Error(`Content: invalid ${f}.path`);
    if (key === 'address' && !safeAddress(url)) throw Error(`Content: invalid ${f}.address`);
    if (key === 'document') { const doc = library.documents?.find(document => document.id === url); if (!doc) throw Error(`Content: missing ${f}.document ${url}`); url = text(documentUrl(doc), `${f}.document ${doc.id} URL`); }
    return `<a href="${esc(url)}">${esc(label)}</a>`;
  };
}

/**
 * Shared ordered, nested-validated story/contact trailing text markup.
 * @clause DES-CNT-1, DES-CNT-2, DES-CON-2, DES-LNK-1, DES-TPL-3
 */
export function renderTextSections(sections: TextSection[] | undefined, link: (value: unknown, field: string) => string, pageTitle?: string, photo?: (id: string) => { image: LibraryImage; src: string }): string {
  return Array.from(sections ?? []).map((value, i) => {
    const f = `textSections[${i}]`, s = object(value, f); let body: string;
    if (s.kind === 'text') body = `${s.heading === undefined || text(s.heading, `${f}.heading`).toLowerCase() === pageTitle?.toLowerCase() ? '' : `<h2>${esc(s.heading)}</h2>`}<div class="c-text-body">${bodyHtml(text(s.body, `${f}.body`))}</div>`;
    else if (s.kind === 'questions') { if (!Array.isArray(s.questions)) throw Error(`Content: invalid ${f}.questions`); body = `<dl>${Array.from(s.questions).map((v: unknown, j: number) => { const qf = `${f}.questions[${j}]`, q = object(v,qf); return `<dt>${esc(text(q.question,`${qf}.question`))}</dt><dd class="c-answer">${bodyHtml(text(q.answer,`${qf}.answer`))}</dd>`; }).join('')}</dl>`; }
    else if (s.kind === 'links') { if (!Array.isArray(s.links)) throw Error(`Content: invalid ${f}.links`); body = `<h2>${esc(text(s.title,`${f}.title`))}</h2>${s.intro === undefined ? '' : `<p>${optional(s.intro,`${f}.intro`)}</p>`}<ul>${Array.from(s.links).map((l: unknown,j: number) => `<li>${link(l,`${f}.links[${j}]`)}</li>`).join('')}</ul>`; }
    else if (s.kind === 'contact') {
      const fields = ['kind', 'title', 'name', 'intro', 'image', 'email', 'phone', 'address', 'hours', 'reach_label', 'address_label', 'hours_label', 'socials', 'action'];
      if (Object.keys(s).some(k => !fields.includes(k))) throw Error(`Content: unknown ${f} field`);
      const value = (key: string) => { const v = s[key]; if (v == null) return ''; if (typeof v !== 'string') throw Error(`Content: invalid ${f}.${key}`); return v.trim() ? v : ''; };
      const heading = (key: string) => { const v = value(key); return v && !(key === 'title' && v.toLowerCase() === pageTitle?.toLowerCase()) ? `<h2>${esc(v)}</h2>` : ''; };
      const prose = (key: string) => { const v = value(key); return v ? `<div class="c-text-body">${bodyHtml(v)}</div>` : ''; };
      const contactLink = (v: unknown, field: string) => {
        const l = object(v, field);
        if (Object.keys(l).some(k => !['label', 'path', 'address', 'document'].includes(k))) throw Error(`Content: unknown ${field} link field`);
        return link(v, field);
      };
      const destination = (key: string) => {
        const v = s[key]; if (v == null || v === '') return '';
        if (key === 'email' || key === 'phone') {
          const l = object(v, `${f}.${key}`);
          if (typeof l.address !== 'string' || !contactAddress(key, l.address)) throw Error(`Content: invalid ${f}.${key}`);
        }
        return contactLink(v, `${f}.${key}`);
      };
      let image = '';
      const id = value('image');
      if (id) {
        if (!photo) throw Error(`Content: missing ${f} photo resolver`);
        const resolved = photo(id), im = resolved.image;
        for (const key of ['width', 'height'] as const) if (!Number.isInteger(im[key]) || im[key] <= 0) throw Error(`Content: invalid ${f}.image.${key}`);
        image = `<figure class="c-contact-photo"><img src="${esc(text(resolved.src, `${f}.image URL`))}" width="${im.width}" height="${im.height}" alt="${esc(text(im.alt, `${f}.image.alt`))}"></figure>`;
      }
      let socials = '';
      if (s.socials != null) {
        if (!Array.isArray(s.socials)) throw Error(`Content: invalid ${f}.socials`);
        socials = s.socials.map((v: unknown, j: number) => `<li>${contactLink(v, `${f}.socials[${j}]`)}</li>`).join('');
      }
      const details = heading('title') + prose('name') + prose('intro') + heading('reach_label') + destination('email') + destination('phone') + heading('address_label') + prose('address') + heading('hours_label') + prose('hours') + (socials ? `<ul>${socials}</ul>` : '') + destination('action');
      if (!image && !details) return '';
      body = image + (details ? `<div class="c-contact-details">${details}</div>` : '');
    }
    else throw Error(`Content: invalid ${f}.kind`);
    return `<section class="c-text-section" data-kind="${s.kind}">${body}</section>`;
  }).join('');
}
