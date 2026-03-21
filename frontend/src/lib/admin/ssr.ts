import type { AstroGlobal } from 'astro';
import type { ImagesResponse, SiteConfig } from '../types';
import { getImages } from '../data-api';
import { getAdminMe } from './auth';
import { getAdminSite } from './data-api';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	return `${Astro.url.origin}/api`;
}

export function forwardCookieHeaders(Astro: AstroGlobal): { cookie: string } {
	return {
		cookie: Astro.request.headers.get('cookie') ?? '',
	};
}

export async function requireAdminOrRedirect(Astro: AstroGlobal): Promise<Response | null> {
	try {
		await getAdminMe({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
		return null;
	} catch (e) {
		const maybeStatus = e && typeof e === 'object' && 'status' in e ? (e as any).status : undefined;
		if (maybeStatus === 401 || maybeStatus === 403) {
			return Astro.redirect('/admin/auth');
		}
		throw e;
	}
}

export async function loadAdminSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	return await getAdminSite({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
}

export async function loadAdminImages(Astro: AstroGlobal): Promise<ImagesResponse> {
	const data = await getImages({ apiBaseUrl: getSsrApiBaseUrl(Astro), headers: forwardCookieHeaders(Astro) });
	return Array.isArray(data) ? data : [];
}
