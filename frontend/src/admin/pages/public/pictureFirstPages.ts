import { normalizeCmsPage } from '../core/normalize';
import type { CmsPage } from '../core/types';

/** Internal public-page projection plus a content-free unpublished-address marker.
 * Never used by Classic, browser callers, previews or exports.
 * @clause DES-ALL-1
 */
export async function pictureFirstPages(apiBaseUrl: string, host: string, path: string): Promise<CmsPage[]> {
  const url = new URL('/internal/picture-first/pages', apiBaseUrl);
  url.searchParams.set('path', path);
  const controller = new AbortController();
  let timer: ReturnType<typeof setTimeout> | undefined;
  try {
    return await Promise.race([
      Promise.resolve().then(async () => {
        const response = await fetch(url, { signal: controller.signal, headers: { 'x-forwarded-host': host } });
        if (!response.ok) throw Error(`Picture First pages returned ${response.status}`);
        const data = await response.json();
        if (!Array.isArray(data.items) || typeof data.unpublished !== 'boolean') throw Error('Invalid Picture First pages');
        const pages = data.items.map((item: unknown) => normalizeCmsPage(item));
        // This synthetic row contains no stored draft fields. It is consumed only
        // by the adapter's absence check, never rendered or added to navigation.
        if (data.unpublished) pages.push(normalizeCmsPage({ path, published: false }));
        return pages;
      }),
      new Promise<never>((_, reject) => {
        timer = setTimeout(() => { controller.abort(); reject(Error('Picture First pages timed out')); }, 2000);
      }),
    ]);
  } finally { clearTimeout(timer); }
}
