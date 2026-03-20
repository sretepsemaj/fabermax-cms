import type { AstroGlobal } from 'astro';
import type { SiteConfig } from './types';
import { getSite } from './data-api';

export function forwardCookieHeaders(Astro: AstroGlobal): { cookie: string } {
	return {
		cookie: Astro.request.headers.get('cookie') ?? '',
	};
}

export async function loadAdminSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	try {
		return await getSite({
			headers: forwardCookieHeaders(Astro),
		});
	} catch {
		return { siteName: '', logoPath: '', navItems: [] };
	}
}
