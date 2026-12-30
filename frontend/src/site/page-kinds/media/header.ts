import { inlineHtml } from '../content/text.ts';

/** Optional collection/gallery navigation. Never accepts stored markup.
 * @clause DES-GAL-2
 */
export interface MediaHeaderLink { label: string; href: string }

const escape = (value: string) => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

/** @clause DES-GAL-2 */
export function headerLinks(value: unknown): string {
  if (value === undefined) return '';
  if (!Array.isArray(value)) throw Error('Media: invalid links');
  const links = value.map(link => {
    if (!link || typeof link !== 'object' || Array.isArray(link) || Object.keys(link).some(k => !['label', 'href'].includes(k)) || typeof link.label !== 'string' || !link.label.trim() || typeof link.href !== 'string') throw Error('Media: invalid link');
    const href = link.href.trim();
    const path = href === '/' || (/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(href) && href.split('/').every((p: string) => p !== '.' && p !== '..'));
    let external = false;
    if (/^https?:\/\/[^\s\\]+$/i.test(href)) {
      try { const url = new URL(href); external = !!url.hostname && !url.username && !url.password; } catch { /* invalid URL */ }
    }
    if (!path && !external) throw Error('Media: invalid link address');
    return `<a href="${escape(href)}" style="display:block;min-height:44px;overflow-wrap:anywhere">${escape(link.label.trim())}</a>`;
  });
  return links.length ? `<nav aria-label="Related links">${links.join('')}</nav>` : '';
}

/** @clause DES-GAL-2, DES-LNK-1 */
export function headerIntro(value: unknown): string {
  if (value === undefined || value === '') return '';
  if (typeof value !== 'string') throw Error('Media: invalid intro');
  return value.trim() ? `<p style="overflow-wrap:anywhere">${inlineHtml(value)}</p>` : '';
}
