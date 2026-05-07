import type { AstroGlobal } from 'astro';

import { getSsrApiBaseUrl } from '../../lib/ssr';
import { getHeaderNavSettings, getDefaultHeaderNavSettings } from '../../features/headerNav/public/api';
import type { HeaderNavSettings, NavItem } from '../../features/headerNav/core/types';
import { getCmsPages } from '../../features/pages/public/api';
import { deriveNavItemsFromCmsPages } from '../../features/pages/public/deriveNavItems';
import { getSiteSettings } from '../../features/site/public/api';
import type { SiteSettings } from '../../features/site/core/types';

export async function loadSiteConfig(
	Astro: AstroGlobal,
): Promise<{ site: SiteSettings; headerNav: HeaderNavSettings; navItems: NavItem[] }> {
	const apiBaseUrl = getSsrApiBaseUrl(Astro);
	const site = await getSiteSettings({ apiBaseUrl });

	let headerNav: HeaderNavSettings;
	try {
		headerNav = await getHeaderNavSettings({ apiBaseUrl });
	} catch (error) {
		const endpoint = '/public/v1/header-nav';
		const requestedUrl = `${String(apiBaseUrl || '').replace(/\/+$/, '')}${endpoint}`;
		const maybeStatus =
			error && typeof error === 'object' && 'status' in error ? (error as { status?: unknown }).status : undefined;
		const maybeDetail =
			error && typeof error === 'object' && 'detail' in error ? (error as { detail?: unknown }).detail : undefined;

		console.error('[public header-nav] fetch failed', {
			apiBaseUrl,
			endpoint,
			requestedUrl,
			status: maybeStatus,
			detail: maybeDetail,
			error,
		});

		headerNav = getDefaultHeaderNavSettings();
	}

	let navItems: NavItem[] = [];
	try {
		const pages = await getCmsPages({ apiBaseUrl });
		navItems = deriveNavItemsFromCmsPages(pages);
	} catch {
		navItems = [];
	}

	return { site, headerNav, navItems };
}
