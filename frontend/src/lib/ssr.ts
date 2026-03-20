import type { AstroGlobal } from 'astro';
import type { ImagesResponse } from './types';
import type { SiteConfig } from './types';
import { getImages, getSite } from './data-api';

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

export async function loadAdminImages(Astro: AstroGlobal): Promise<ImagesResponse> {
	try {
		const data = await getImages({
			headers: forwardCookieHeaders(Astro),
		});
		return Array.isArray(data) ? data : [];
	} catch {
		return [];
	}
}
