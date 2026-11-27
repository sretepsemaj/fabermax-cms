import type { Library } from '../../library.ts';
import type { TextSection } from './index.ts';

const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const text = (v: unknown, f: string): string => { if (typeof v !== 'string' || !v.trim()) throw Error(`Content: invalid ${f}`); return v; };
const object = (v: unknown, f: string): any => { if (!v || typeof v !== 'object' || Array.isArray(v)) throw Error(`Content: invalid ${f}`); return v; };
const optional = (v: unknown, f: string): string => { if (v === undefined) return ''; if (typeof v !== 'string') throw Error(`Content: invalid ${f}`); return esc(v); };

/**
 * Blank-line bodies retain every part exactly; single-part bodies retain legacy markup.
 * @clause DES-TPL-3
 */
export function bodyHtml(value: string): string {
  return value.includes('\n\n') ? value.split('\n\n').map(part => `<p>${esc(part)}</p>`).join('') : esc(value);
}

export const safeAddress = (s: string): boolean => {
  if (/[\s\x00-\x1f\x7f\\]/.test(s)) return false;
  if (/^https?:\/\//i.test(s)) { try { return !!new URL(s).hostname; } catch { return false; } }
  return /^(?:mailto:[^:]+|tel:[+\d][\d().+-]*)$/i.test(s);
};

/** Validate original destinations before escaping callback results. */
export function contentLink(library: Library, documentUrl: (document: NonNullable<Library['documents']>[number]) => string): (value: unknown, field: string) => string {
  return (value, f) => {
    const l = object(value, f), label = text(l.label, `${f}.label`);
    const keys = ['path','address','document'].filter(k => Object.hasOwn(l,k));
    if (keys.length !== 1) throw Error(`Content: invalid ${f} destination union`);
    const key = keys[0]; let url = text(l[key], `${f}.${key}`);
    if (key === 'path' && !(url === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(url) && url.split('/').every(s => s !== '.' && s !== '..')))) throw Error(`Content: invalid ${f}.path`);
    if (key === 'address' && !safeAddress(url)) throw Error(`Content: invalid ${f}.address`);
    if (key === 'document') { const doc = library.documents?.find(document => document.id === url); if (!doc) throw Error(`Content: missing ${f}.document ${url}`); url = text(documentUrl(doc), `${f}.document ${doc.id} URL`); }
    return `<a href="${esc(url)}">${esc(label)}</a>`;
  };
}

/**
 * Shared ordered, nested-validated story/contact trailing text markup.
 * @clause DES-TPL-3
 */
export function renderTextSections(sections: TextSection[] | undefined, link: (value: unknown, field: string) => string): string {
  return Array.from(sections ?? []).map((value, i) => {
    const f = `textSections[${i}]`, s = object(value, f); let body: string;
    if (s.kind === 'text') body = `${s.heading === undefined ? '' : `<h2>${esc(text(s.heading, `${f}.heading`))}</h2>`}<div class="c-text-body">${bodyHtml(text(s.body, `${f}.body`))}</div>`;
    else if (s.kind === 'questions') { if (!Array.isArray(s.questions)) throw Error(`Content: invalid ${f}.questions`); body = `<dl>${Array.from(s.questions).map((v: unknown, j: number) => { const qf = `${f}.questions[${j}]`, q = object(v,qf); return `<dt>${esc(text(q.question,`${qf}.question`))}</dt><dd class="c-answer">${bodyHtml(text(q.answer,`${qf}.answer`))}</dd>`; }).join('')}</dl>`; }
    else if (s.kind === 'links') { if (!Array.isArray(s.links)) throw Error(`Content: invalid ${f}.links`); body = `<h2>${esc(text(s.title,`${f}.title`))}</h2>${s.intro === undefined ? '' : `<p>${optional(s.intro,`${f}.intro`)}</p>`}<ul>${Array.from(s.links).map((l: unknown,j: number) => `<li>${link(l,`${f}.links[${j}]`)}</li>`).join('')}</ul>`; }
    else throw Error(`Content: invalid ${f}.kind`);
    return `<section class="c-text-section" data-kind="${s.kind}">${body}</section>`;
  }).join('');
}
