/** @clause DES-PAG-1 */
export interface PageHead {
  title?: string;
  lang?: string;
  description?: string;
  canonical?: string;
  ogTitle?: string;
  ogDescription?: string;
  ogUrl?: string;
  robots?: string;
}

/** @clause DES-PAG-1 */
export interface PageOptions {
  head?: PageHead;
  href?: (sitePath: string) => string;
}

const escape = (value: string): string => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const decode = (value: string): string => value.replace(/&(amp|lt|gt|quot|#39);/g, (_, name: string) => ({ amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'" })[name]!);

/** Apply optional context to the templates' generated document, never stored HTML.
 * Anchors are transformed only after original destination validation by renderers.
 * Images and scripts are deliberately untouched; active navigation is already selected.
 * @clause DES-LNK-1, DES-PAG-1, DES-PAG-2
 */
export function pageContext(html: string, options?: PageOptions): string {
  if (options?.href) {
    html = html.replace(/(<a\b[^>]*\bhref=")([^"]*)(")/g, (match, before: string, value: string, after: string) => {
      const path = decode(value);
      if (!path.startsWith('/') || path.startsWith('//')) return match;
      // Validated owner addresses can include a query or fragment. Unmarked
      // template links retain the strict CMS page-path contract.
      if (!before.startsWith('<a data-site-address ') &&
        (!(path === '/' || /^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(path)) || path.split('/').some(part => part === '.' || part === '..'))) throw Error(`Page: invalid site path ${path}`);
      return before + escape(options.href!(path)) + after;
    });
  }
  const head = options?.head;
  if (!head) return html;
  if (head.title !== undefined) html = html.replace(/<title>[^<]*<\/title>/, () => `<title>${escape(head.title!)}</title>`);
  if (head.lang !== undefined) html = html.replace('<html>', `<html lang="${escape(head.lang)}">`);
  let tags = '';
  const meta = (attribute: string, name: string, value: string | undefined) => { if (value !== undefined && (!name.endsWith('description') || value.trim() !== '')) tags += `<meta ${attribute}="${name}" content="${escape(value)}">`; };
  meta('name', 'description', head.description);
  if (head.canonical !== undefined) tags += `<link rel="canonical" href="${escape(head.canonical)}">`;
  meta('property', 'og:title', head.ogTitle);
  meta('property', 'og:description', head.ogDescription);
  meta('property', 'og:url', head.ogUrl);
  meta('property', 'og:type', 'website');
  meta('name', 'twitter:card', 'summary');
  meta('name', 'twitter:title', head.ogTitle);
  meta('name', 'twitter:description', head.ogDescription);
  meta('name', 'robots', head.robots);
  return html.replace('<meta name="viewport" content="width=device-width, initial-scale=1">', value => value + tags);
}
