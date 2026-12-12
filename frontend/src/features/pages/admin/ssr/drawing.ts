import type { AstroGlobal } from 'astro';
import type { CmsPage } from '../../core/types';
import type { SiteConfig } from '../../../siteConfig/core/types';
import type { SlotLayoutChoice } from '../../sections/core/slotSection';
import { renderSitePage } from '../../../../designs/picture-first/site';
import { MappingError } from '../../../../designs/picture-first/page-photos';
import { ownerFailureMessage } from '../../../../designs/picture-first/failure';
import { publicPageHead } from '../../../../designs/picture-first/public-head';
import { getCmsPages } from '../../public/api';
import { getAllMedia } from '../../../media/public/api';
import { getFooterSettings } from '../../../footer/public/api';
import { pictureFirstCopies } from '../../public/pictureFirstCopies';
import { loadAdminSiteConfig } from '../../../siteConfig/admin/ssr';
import { getSsrApiBaseUrl, forwardCookieHeaders } from '../../../../lib/ssr';
import { fromSitePath, withBasePath } from '../../../../lib/publicPath';
import { apiFetch } from '../../../../lib/api';
import { contentSectionRegistry } from '../../templates/content/sections/registry';
import { contactSectionRegistry } from '../../templates/contact/sections/registry';
import { homeSectionRegistry } from '../../templates/home/sections/registry';

export interface DrawingNotice { message: string; technical: string; drawnAt?: string }

/** Request-local public drawing inputs; never thumbnails, link-picker rows or kept HTML.
 * Footer failure is optional chrome, just as on the public response path.
 * @clause DES-ALL-2
 */
async function drawingSnapshot(Astro: AstroGlobal, suppliedPages?: CmsPage[]) {
  if (!import.meta.env.SSR) throw Error('Drawing diagnostics require SSR');
  const options = { apiBaseUrl: getSsrApiBaseUrl(Astro) };
  const [pages, media, footer] = await Promise.all([
    suppliedPages ? Promise.resolve(suppliedPages.filter(page => page.published)) : getCmsPages(options),
    getAllMedia(options),
    getFooterSettings(options).catch(() => undefined),
  ]);
  return { pages, media, footer };
}

/** Use the existing admin label, never a saved ID or a technical layout key. */
function sectionLabel(page: CmsPage, error: unknown, layouts: SlotLayoutChoice[]): string | undefined {
  if (!(error instanceof MappingError) || error.sectionPosition === undefined) return;
  const content = page.content;
  if (!content || Array.isArray(content) || !Array.isArray(content.sections)) return;
  const section = content.sections[error.sectionPosition - 1];
  if (!section || typeof section !== 'object') return;
  if (section.type === 'slot_section') return layouts.find(layout => layout.key === section.layout)?.label;
  return (contentSectionRegistry[section.type] ?? contactSectionRegistry[section.type] ?? homeSectionRegistry[section.type])?.label;
}

function notice(page: CmsPage, error: unknown, layouts: SlotLayoutChoice[]): DrawingNotice {
  return { message: ownerFailureMessage(error, sectionLabel(page, error, layouts)),
    technical: error instanceof Error ? error.message : String(error) };
}

async function draw(Astro: AstroGlobal, site: SiteConfig, page: CmsPage, snapshot: Awaited<ReturnType<typeof drawingSnapshot>>) {
  // The saved editor page is authoritative; the rest is the full public snapshot.
  const pages = snapshot.pages.filter(item => item.path !== page.path);
  pages.push(page);
  const canonical = new URL(fromSitePath(page.path), Astro.site ?? Astro.url.origin).href;
  const result = await renderSitePage({ site, ...snapshot, pages, path: page.path,
    page: publicPageHead({ site, page, canonical }), href: fromSitePath, imageUrl: withBasePath });
  if (result.kind === 'classic') throw result.error;
  if (result.kind === 'not_found') throw Error('Saved page was not found by the Picture First renderer');
}

/** Saved published-page diagnosis only; drafts never claim a visitor copy is being served.
 * @clause DES-ALL-2
 */
export async function editorDrawingNotice(Astro: AstroGlobal, site: SiteConfig | null, page: CmsPage, layouts: SlotLayoutChoice[]): Promise<DrawingNotice | undefined> {
  if (site?.identity?.page_design !== 'picture_first' || !page.published) return;
  try {
    await draw(Astro, site, page, await drawingSnapshot(Astro));
    return;
  } catch (error) {
    const failure = notice(page, error, layouts);
    try {
      const copy = await pictureFirstCopies(Astro, site, page.path).read();
      if (copy) failure.drawnAt = copy.drawn_at;
    } catch { /* No date is invented when the existing copy cannot be read. */ }
    return failure;
  }
}

/** One settings gate and one shared snapshot per Pages screen, with no draft draws or copies.
 * @clause DES-ALL-2
 */
export async function pageDrawingFailures(Astro: AstroGlobal, pages: CmsPage[]): Promise<Map<number, string>> {
  const failures = new Map<number, string>();
  const site = await loadAdminSiteConfig(Astro).catch(() => null);
  if (site?.identity?.page_design !== 'picture_first') return failures;
  const published = pages.filter(page => page.published);
  if (!published.length) return failures;
  const errors = new Map<CmsPage, unknown>();
  try {
    const snapshot = await drawingSnapshot(Astro, published);
    for (const page of published) {
      try { await draw(Astro, site, page, snapshot); }
      catch (error) { errors.set(page, error); }
    }
  } catch (error) { for (const page of published) errors.set(page, error); }
  let layouts: SlotLayoutChoice[] = [];
  if ([...errors.values()].some(error => error instanceof MappingError && error.sectionPosition !== undefined)) {
    try {
      const data = await apiFetch<{ items?: SlotLayoutChoice[] }>('/admin/v1/slot-layouts', {
        apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro),
      });
      if (Array.isArray(data.items)) layouts = data.items;
    } catch { /* Position and corrective action remain useful without a label. */ }
  }
  for (const [page, error] of errors) failures.set(page.id, notice(page, error, layouts).message);
  return failures;
}
