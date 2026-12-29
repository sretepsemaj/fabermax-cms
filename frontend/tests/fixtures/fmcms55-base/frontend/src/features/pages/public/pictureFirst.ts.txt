import type { AstroGlobal } from 'astro';
import type { SiteConfig } from '../../siteConfig/core/types';
import type { CmsPage } from '../core/types';
import { getCmsPages } from './api';
import { getAllMedia } from '../../media/public/api';
import { getHeaderNavSettings } from '../../headerNav/public/api';
import { getFooterSettings } from '../../footer/public/api';
import { getSsrApiBaseUrl } from '../../../lib/ssr';
import { fromSitePath, withoutBasePath, withBasePath } from '../../../lib/publicPath';
import { renderSitePage } from '../../../designs/picture-first/site';
import { galleryForAll } from '../../../designs/picture-first/gallery';
import { renderNotFound } from '../../../designs/picture-first/templates/not-found';
import { renderAdminBar } from '../../../designs/picture-first/admin-bar';
import { publicPageHead, pictureGalleryTitle } from '../../../designs/picture-first/public-head';
import { pictureFirstCopies, copyFailure } from './pictureFirstCopies';
import { drawPictureFirstExport, PictureFirstExportError } from '../../export/pictureFirst';

/** Keep malformed visitor paths available for not-found handling. */
export function decodedSitePath(path: string): string {
  try { return decodeURIComponent(path); } catch { return path; }
}

/** All visitor routes terminate here. Only ordinary live requests use kept copies.
 * @clause DES-ONE-1, DES-ALL-1, DES-ALL-2, DES-ALL-4, DES-GAL-3, DES-SWT-3
 */
export async function pictureFirstResponse(Astro: AstroGlobal, site: SiteConfig | null, path: string, previewPage?: CmsPage): Promise<Response> {
  if (!site) {
    if (process.env.CMS_EXPORT_SNAPSHOT_DIR) throw new PictureFirstExportError(path, Error('Site unavailable'));
    return new Response('Site not found', { status: 404 });
  }
  const sitePath = path.replace(/\/+$/, '') || '/';
  const identity = `${site.id}@${Astro.request?.headers.get('x-forwarded-host') || Astro.url.host}`;
  const requestPath = withoutBasePath(Astro.url.pathname).replace(/\/+$/, '');
  const preview = requestPath === '/admin/preview';
  const visitorExport = !preview && Boolean(process.env.CMS_EXPORT_SNAPSHOT_DIR);
  const ordinary = !preview && !Astro.locals.demoSignupUrl && !Astro.isPrerendered && !process.env.CMS_EXPORT_SNAPSHOT_DIR;
  const member = ordinary && Astro.locals.siteMember === true && Astro.isPrerendered === false;
  let pages: CmsPage[] = [], page: CmsPage | undefined;
  let failureReason: string | undefined;
  let footer: Awaited<ReturnType<typeof getFooterSettings>> | undefined;
  let header: Awaited<ReturnType<typeof getHeaderNavSettings>> | undefined;
  const response = (html: string, status: number, drawnAt?: string) => {
    if (member) html = html.replace(/<\/body>/i, end => renderAdminBar(page ? `/admin/pages/${page.id}` : '/admin') + end);
    return new Response(html, { status, headers: { 'content-type': 'text/html; charset=utf-8', ...(drawnAt ? { 'X-Picture-First-Copy': drawnAt } : {}) } });
  };
  const missing = () => {
    try { return response(renderNotFound({ site, pages, header, path: sitePath, href: fromSitePath, imageUrl: withBasePath, ...(footer ? { footer } : {}) }), 404); }
    catch {
      // Even corrupt chrome/settings must never send visitors back to Classic.
      let homePath = '/';
      try { homePath = fromSitePath('/'); } catch { /* Emergency document has no dependencies. */ }
      const home = homePath.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
      return response(`<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found</title></head><body><h1>Page not found</h1><a href="${home}">Home</a></body></html>`, 404);
    }
  };
  try {
    const apiBaseUrl = getSsrApiBaseUrl(Astro);
    // Settle independently: known unpublished/absent addresses outrank unrelated failures.
    // The microtask wrapper also captures synchronous boundary failures.
    const [loadedPages, loadedMedia, loadedFooter, loadedHeader] = await Promise.allSettled([
      Promise.resolve().then(() => getCmsPages({ apiBaseUrl, ...(ordinary ? { pictureFirstAddress: {
        path: sitePath,
        host: Astro.request?.headers.get('x-forwarded-host') || Astro.request?.headers.get('host') || Astro.url.host,
      } } : {}) })),
      Promise.resolve().then(() => getAllMedia({ apiBaseUrl })),
      Promise.resolve().then(() => getFooterSettings({ apiBaseUrl })),
      Promise.resolve().then(() => getHeaderNavSettings({ apiBaseUrl })),
    ]);
    if (loadedHeader.status === 'fulfilled') header = loadedHeader.value;
    if (loadedFooter.status === 'fulfilled') footer = loadedFooter.value;
    if (loadedPages.status === 'fulfilled') pages = loadedPages.value;
    if (preview && previewPage) {
      // The renderer draws published pages. Expose just this validated revision
      // in the request-local snapshot, never to the public API or copy store.
      const selected = { ...previewPage, published: true };
      pages = pages.some(item => item.path === selected.path)
        ? pages.map(item => item.path === selected.path ? selected : item) : [...pages, selected];
    }
    const knownPage = pages.find(item => item.path === sitePath);
    page = knownPage?.published ? knownPage : undefined;
    const media = loadedMedia.status === 'fulfilled' ? loadedMedia.value : [];
    const picture = !knownPage ? media.find(item => item.media_type === 'image' && item.media_role === 'media_image' &&
      item.collection && item.category && item.slug && `/${item.collection}/${item.category}/${item.slug}` === sitePath) : undefined;
    // Only /collection/category/slug can be a picture address. A missing ordinary
    // page at any other shape is already known absent even if media loading failed.
    const canBePicture = /^\/[^/]+\/[^/]+\/[^/]+$/.test(sitePath);
    const grid = galleryForAll(pages, media, sitePath);
    if (ordinary && ((knownPage && !knownPage.published) ||
      (loadedPages.status === 'fulfilled' && !page && (!canBePicture ||
        (loadedMedia.status === 'fulfilled' && !picture && !grid))))) return missing();
    if (loadedPages.status === 'rejected') throw loadedPages.reason;
    if (loadedMedia.status === 'rejected') throw loadedMedia.reason;
    if (loadedHeader.status === 'rejected') throw loadedHeader.reason;
    if (visitorExport && loadedFooter.status === 'rejected') throw loadedFooter.reason;
    const canonical = grid && decodedSitePath(requestPath) === sitePath ? new URL(fromSitePath(sitePath), Astro.site ?? Astro.url).href
      : Astro.site ? new URL(fromSitePath(withoutBasePath(Astro.url.pathname)), Astro.site).href : Astro.url.href;
    if (visitorExport) {
      const drawn = await drawPictureFirstExport({ site, pages, media, footer, header }, sitePath, canonical);
      return response(drawn.html, drawn.status);
    }
    const result = await renderSitePage({ site, pages, media, header, path: sitePath,
      page: publicPageHead({ site, page, picture, galleryTitle: pictureGalleryTitle(pages, picture), canonical }), href: fromSitePath, imageUrl: withBasePath,
      ...(footer ? { footer } : {}) });
    if (result.kind !== 'page') {
      if (result.kind === 'not_found') return missing();
      failureReason = result.reason;
      throw result.error;
    }
    if (ordinary) {
      try { pictureFirstCopies(Astro, site, sitePath).save(result.html); }
      catch (error) { copyFailure(identity, sitePath, error); }
    }
    return response(result.html, 200);
  } catch (error) {
    if (visitorExport) throw error instanceof PictureFirstExportError ? error : new PictureFirstExportError(sitePath, error, page);
    if (!ordinary) { console.error('Picture First rendering failed.'); return missing(); }
    copyFailure(identity, sitePath, error, failureReason);
    try {
      const copy = await pictureFirstCopies(Astro, site, sitePath).read();
      if (copy) return response(copy.html, 200, copy.drawn_at);
    } catch { /* A failed copy lookup is also a Picture First 404, never Classic. */ }
    return missing();
  }
}
