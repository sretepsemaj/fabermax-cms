import type { LookHeader } from '../../designs/picture-first/parts/header/lettering';
import type { FooterOptions } from '../../designs/picture-first/parts/footer/index';
import type { CmsPage } from '../pages/core/types';
import type { MediaPublicItem } from '../media/core/types';
import type { SiteConfig } from '../siteConfig/core/types';
import { artworkRoute } from '../media/core/publicRoutes';
import { renderSitePage } from '../../designs/picture-first/site';
import { galleryAllPaths, galleryForAll } from '../../designs/picture-first/gallery';
import { MappingError } from '../../designs/picture-first/page-photos';
import { ownerFailureMessage } from '../../designs/picture-first/failure';
import { publicPageHead, pictureGalleryTitle } from '../../designs/picture-first/public-head';
import { renderNotFound } from '../../designs/picture-first/templates/not-found';
import { fromSitePath, withBasePath } from '../../lib/publicPath';
import { contentSectionRegistry } from '../pages/templates/content/sections/registry';
import { contactSectionRegistry } from '../pages/templates/contact/sections/registry';
import { homeSectionRegistry } from '../pages/templates/home/sections/registry';
import { getExportSiteConfig, getExportPages, getExportMedia, getExportFooter, getExportHeaderNav } from './data';

export interface PictureFirstExportIssue {
  code: 'picture_first_page'; severity: 'error'; location: string; message: string;
  details: { technicalMessage: string; sectionPosition?: number; sectionId?: string; reasonCode?: string };
}

/** The build and checker exchange structured metadata, never parsed English.
 * @clause DES-ALL-4, DES-ALL-2
 */
export class PictureFirstExportError extends Error {
  readonly issue: PictureFirstExportIssue;
  constructor(path: string, error: unknown, page?: CmsPage) {
    let label: string | undefined;
    if (error instanceof MappingError && error.sectionPosition !== undefined) {
      const sections = !Array.isArray(page?.content) ? page?.content?.sections : undefined;
      const section = Array.isArray(sections) ? sections[error.sectionPosition - 1] : undefined;
      // Slot layout labels are server-supplied, not available in the public snapshot.
      // Typed sections have the same local labels the editor uses.
      if (section && section.type !== 'slot_section') label =
        (contentSectionRegistry[section.type] ?? contactSectionRegistry[section.type] ?? homeSectionRegistry[section.type])?.label;
    }
    const issue: PictureFirstExportIssue = {
      code: 'picture_first_page', severity: 'error', location: path,
      message: ownerFailureMessage(error, label),
      details: { technicalMessage: error instanceof Error ? error.message : String(error),
        ...(error instanceof MappingError ? {
          ...(error.sectionPosition !== undefined ? { sectionPosition: error.sectionPosition } : {}),
          ...(error.sectionId !== undefined ? { sectionId: error.sectionId } : {}),
          ...(error.reasonCode !== undefined ? { reasonCode: error.reasonCode } : {}),
        } : {}),
      },
    };
    super(`PICTURE_FIRST_EXPORT_ISSUE ${JSON.stringify(issue)}`);
    this.issue = issue;
  }
}

export interface ExportDrawingSnapshot {
  site: SiteConfig; pages: CmsPage[]; media: MediaPublicItem[];
  footer?: FooterOptions;
  header?: LookHeader;
}

/** Enumerate routes before translation so broken dimensions cannot erase a picture.
 * An existing CMS page, including a draft reservation, takes precedence over a picture.
 * @clause DES-ALL-4, DES-GAL-3
 */
export function requiredPictureFirstPaths({ pages, media }: ExportDrawingSnapshot): string[] {
  const paths = new Set(pages.filter(page => page.published).map(page => page.path));
  for (const item of media) {
    const route = artworkRoute(item);
    if (!route) continue;
    const path = `/${route.collection}/${route.category}/${route.slug}`;
    if (!pages.some(page => page.path === path)) paths.add(path);
  }
  for (const path of galleryAllPaths(pages, media)) paths.add(path);
  return [...paths];
}

/** Shared export chrome, including DES-ALL-1's dependency-free emergency document.
 * @clause DES-ALL-4
 */
export function pictureFirstExportNotFound(snapshot: ExportDrawingSnapshot, path: string): string {
  try { return renderNotFound({ ...snapshot, path, href: fromSitePath, imageUrl: withBasePath }); }
  catch {
    const home = fromSitePath('/').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
    return `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found</title></head><body><h1>Page not found</h1><a href="${home}">Home</a></body></html>`;
  }
}

/** One drawing path for precheck and real visitor snapshot responses; no copies or admin I/O.
 * @clause DES-ALL-4
 */
export async function drawPictureFirstExport(snapshot: ExportDrawingSnapshot, path: string, canonical: string): Promise<{ html: string; status: number }> {
  const page = snapshot.pages.find(page => page.path === path);
  const picture = !page ? snapshot.media.find(item => {
    const route = artworkRoute(item);
    return route && `/${route.collection}/${route.category}/${route.slug}` === path;
  }) : undefined;
  try {
    const result = await renderSitePage({ ...snapshot, path,
      page: publicPageHead({ site: snapshot.site, page: page?.published ? page : undefined, picture, galleryTitle: pictureGalleryTitle(snapshot.pages, picture), canonical }),
      href: fromSitePath, imageUrl: withBasePath });
    if (result.kind === 'page') return { status: result.status, html: localDemoDocument(result.html, canonical) };
    if (result.kind === 'classic') throw result.error;
    if (snapshot.pages.some(item => item.path === path && item.published) || (!page && picture) || galleryForAll(snapshot.pages, snapshot.media, path)) throw Error(`Required published address ${path} was not found by the Picture First renderer`);
    return { html: localDemoDocument(pictureFirstExportNotFound(snapshot, path), canonical), status: 404 };
  } catch (error) { throw new PictureFirstExportError(path, error, page); }
}

/** Private review metadata is export context, not part of the portable design. */
function localDemoDocument(html: string, canonical: string): string {
  if (process.env.CMS_LOCAL_DEMO !== 'true' || !process.env.CMS_EXPORT_SNAPSHOT_DIR) return html;
  const migration = process.env.CMS_LOCAL_PREVIEW_KIND === 'migration';
  const share = new URL(fromSitePath('/demo-assets/share.png'), canonical).href;
  const metadata = `<meta name="robots" content="noindex,nofollow,noarchive"><meta name="format-detection" content="telephone=no,email=no,address=no"><meta property="og:image" content="${share}"><meta name="twitter:image" content="${share}">`;
  const notice = migration ? 'Private migration study · Unapproved proposal · Enquiries disabled' : 'Fictional business · Original illustrations · No live enquiries';
  return html.replace('</head>', metadata + '</head>').replace(/<body\b[^>]*>/i, body => body + `<aside>${notice}</aside>`);
}

export function exportDrawingSnapshot(): ExportDrawingSnapshot {
  return { site: getExportSiteConfig(), pages: getExportPages(), media: getExportMedia(), footer: getExportFooter(), header: getExportHeaderNav() };
}

/** Used only by the deliberately staged visitor-export 404 route.
 * @clause DES-ALL-4
 */
export function exportNotFound(): Response {
  return new Response(localDemoDocument(pictureFirstExportNotFound(exportDrawingSnapshot(), '/404.html'), process.env.CMS_EXPORT_SITE_URL!), {
    status: 404, headers: { 'content-type': 'text/html; charset=utf-8' },
  });
}

export async function checkPictureFirstSnapshot(routes?: Record<string, string>): Promise<PictureFirstExportIssue[]> {
  const snapshot = exportDrawingSnapshot();
  const issues: PictureFirstExportIssue[] = [];
  for (const path of requiredPictureFirstPaths(snapshot)) {
    try {
      const result = await drawPictureFirstExport(snapshot, path, new URL(fromSitePath(path), process.env.CMS_EXPORT_SITE_URL).href);
      if (routes) routes[path] = result.html;
    }
    catch (error) {
      if (!(error instanceof PictureFirstExportError)) throw error;
      issues.push(error.issue);
    }
  }
  return issues;
}
