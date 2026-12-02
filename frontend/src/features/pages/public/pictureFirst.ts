import type { AstroGlobal } from 'astro';
import type { SiteConfig } from '../../siteConfig/core/types';
import { getCmsPages } from './api';
import { getAllMedia } from '../../media/public/api';
import { getFooterSettings } from '../../footer/public/api';
import { getSsrApiBaseUrl } from '../../../lib/ssr';
import { fromSitePath, withoutBasePath, withBasePath } from '../../../lib/publicPath';
import { renderSitePage } from '../../../designs/picture-first/site';
import { renderAdminBar } from '../../../designs/picture-first/admin-bar';
import { publicPageHead } from '../../../designs/picture-first/public-head';

/** Decoding is optional for Classic fallback, including malformed visitor paths. */
export function decodedSitePath(path: string): string {
  try { return decodeURIComponent(path); } catch { return path; }
}

export async function pictureFirstResponse(Astro: AstroGlobal, site: SiteConfig | null, path: string): Promise<Response | null> {
  if (site?.identity.page_design !== 'picture_first' || Astro.locals.demoSignupUrl ||
    (process.env.CMS_LOCAL_DEMO === 'true' && Boolean(process.env.CMS_EXPORT_SNAPSHOT_DIR))) return null;
  try {
    const apiBaseUrl = getSsrApiBaseUrl(Astro);
    const [pages, media, footer] = await Promise.all([getCmsPages({ apiBaseUrl }), getAllMedia({ apiBaseUrl }),
      getFooterSettings({ apiBaseUrl }).catch(() => undefined)]);
    const sitePath = path.replace(/\/+$/, '') || '/';
    const page = pages.find(item => item.published && item.path === sitePath);
    const picture = !pages.some(item => item.path === sitePath) ? media.find(item =>
      item.media_type === 'image' && item.media_role === 'media_image' &&
      item.collection && item.category && item.slug &&
      Number.isInteger(item.width) && Number.isInteger(item.height) && item.width! > 0 && item.height! > 0 &&
      `/${item.collection}/${item.category}/${item.slug}` === sitePath) : undefined;
    const canonical = Astro.site ? new URL(fromSitePath(withoutBasePath(Astro.url.pathname)), Astro.site).href : Astro.url.href;
    const result = await renderSitePage({ site, pages, media, path: sitePath,
      page: publicPageHead({ site, page, picture, canonical }), href: fromSitePath, imageUrl: withBasePath,
      ...(footer ? { footer } : {}) });
    if (result.kind !== 'page') return null;
    const preview = /(?:^|\/)admin\/preview(?:\/|$)/.test(Astro.url.pathname);
    const member = Astro.locals.siteMember === true && Astro.isPrerendered === false && !preview && !process.env.CMS_EXPORT_SNAPSHOT_DIR;
    const html = member ? result.html.replace(/<\/body>/i, end => renderAdminBar(page ? `/admin/pages/${page.id}` : '/admin') + end) : result.html;
    return new Response(html, { status: 200, headers: { 'content-type': 'text/html; charset=utf-8' } });
  } catch {
    console.error('Picture First rendering failed; using Classic.');
    return null;
  }
}
