import type { AstroGlobal } from 'astro';

import { getSsrApiBaseUrl } from '../../../lib/ssr';
import { getSiteSettings } from '../../site/public/api';
import { getCmsPageByPath, getCmsPages } from './api';
import type { CmsPage } from '../core/types';
import type { SiteSettings } from '../../site/core/types';


export async function loadCmsPages(Astro: AstroGlobal): Promise<CmsPage[]> {
	return await getCmsPages({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadPage(Astro: AstroGlobal, path: string): Promise<CmsPage> {
	return await getCmsPageByPath(path, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadSiteSettings(Astro: AstroGlobal): Promise<SiteSettings> {
	return await getSiteSettings({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}
