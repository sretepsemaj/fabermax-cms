import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../lib/api';
import { getCmsPageByPath, getCmsPages, getSiteConfig, getSiteSettings } from './api';
import type { CmsPage } from '../core/types';
import type { NavItem } from '../../headerNav/core/types';
import type { HeaderNavSettings } from '../../headerNav/core/types';
import type { SiteSettings } from '../../site/core/types';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${Astro.url.origin}${normalized}`;
		return normalized;
	}
	return `${Astro.url.origin}/api`;
}

export async function loadCmsPages(Astro: AstroGlobal): Promise<CmsPage[]> {
	return await getCmsPages({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadPage(Astro: AstroGlobal, path: string): Promise<CmsPage> {
	return await getCmsPageByPath(path, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadSiteConfig(
	Astro: AstroGlobal,
): Promise<{ site: SiteSettings; headerNav: HeaderNavSettings; navItems: NavItem[] }> {
	return await getSiteConfig({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadSiteSettings(Astro: AstroGlobal): Promise<SiteSettings> {
	return await getSiteSettings({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}
