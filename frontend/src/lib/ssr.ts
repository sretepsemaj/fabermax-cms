import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from './api';
import type { ImageItem, ImagesResponse, SiteConfig } from './types';
import { getFeaturedImages, getImageByPath, getImages, getSite } from './dataAPI';

function getSsrApiBaseUrl(Astro: AstroGlobal): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${Astro.url.origin}${normalized}`;
		return normalized;
	}
	return `${Astro.url.origin}/api`;
}

export function forwardCookieHeaders(Astro: AstroGlobal): { cookie: string } {
	return {
		cookie: Astro.request.headers.get('cookie') ?? '',
	};
}

export async function loadImages(Astro: AstroGlobal): Promise<ImagesResponse> {
	const data = await getImages({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadFeaturedImages(Astro: AstroGlobal, options: { limit?: number } = {}): Promise<ImagesResponse> {
	const data = await getFeaturedImages({ apiBaseUrl: getSsrApiBaseUrl(Astro), limit: options.limit });
	return Array.isArray(data) ? data : [];
}

export async function loadSiteConfig(Astro: AstroGlobal): Promise<SiteConfig> {
	return await getSite({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadImageByPath(
	Astro: AstroGlobal,
	options: { section: string; category: string; slug: string },
): Promise<ImageItem> {
	return await getImageByPath({
		section: options.section,
		category: options.category,
		slug: options.slug,
		apiBaseUrl: getSsrApiBaseUrl(Astro),
	});
}
