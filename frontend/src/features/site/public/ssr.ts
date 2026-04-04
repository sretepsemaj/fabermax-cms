import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../lib/api';
import { getSite } from '../core/api';
import { getCmsPages } from '../../pages/public/api';
import { deriveNavItemsFromCmsPages } from '../../headerNav/core/deriveNavItems';
import type { NavItem, SiteConfig, SiteSettings } from '../core/types';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);

	if (normalized) {
		if (normalized.startsWith('/')) return `${Astro.url.origin}${normalized}`;
		return normalized;
	}

	return `${Astro.url.origin}/api`;
}

export async function loadSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	const apiBaseUrl = getSsrApiBaseUrl(Astro);
	const site = await getSite({ apiBaseUrl });

	let navItems: NavItem[] = [];

	try {
		const pages = await getCmsPages({ apiBaseUrl });
		navItems = deriveNavItemsFromCmsPages(pages);
	} catch {
		navItems = [];
	}

	return { ...site, navItems };
}

export async function loadSiteSettings(Astro: AstroGlobal): Promise<SiteSettings> {
	const apiBaseUrl = getSsrApiBaseUrl(Astro);
	return await getSite({ apiBaseUrl });
}