import type { AstroGlobal } from 'astro';

import { getSsrApiBaseUrl } from '../../../lib/ssr';
import { getSiteConfig } from '../../siteConfig/public/api';
import { getCmsPageByPath, getCmsPages } from './api';
import type { CmsPage } from '../core/types';
import type { SiteConfig } from '../../siteConfig/core/types';


export async function loadCmsPages(Astro: AstroGlobal): Promise<CmsPage[]> {
	return await getCmsPages({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadPage(Astro: AstroGlobal, path: string): Promise<CmsPage> {
	return await getCmsPageByPath(path, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

/**
 * A page and its site's settings, for CmsPageRenderer; either is null when it
 * could not be loaded. Load it in the page's own frontmatter: only there can
 * the page still answer 404 when the page is missing.
 */
export async function loadCmsPage(
	Astro: AstroGlobal,
	path: string,
): Promise<{ site: SiteConfig | null; page: CmsPage | null }> {
	const apiBaseUrl = getSsrApiBaseUrl(Astro);
	const [site, page] = await Promise.all([
		getSiteConfig({ apiBaseUrl }).catch(() => null),
		getCmsPageByPath(path, { apiBaseUrl }).catch(() => null),
	]);
	return { site, page };
}

export async function loadSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	return await getSiteConfig({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}
