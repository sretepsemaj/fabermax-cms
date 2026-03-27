import type { AstroGlobal } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from './api';
import type { AboutConfig, ContactConfig, ImageItem, ImagesResponse, SiteConfig, SitePage, StoryResponse } from './types';
import {
	getAbout,
	getContact,
	getFeaturedImages,
	getImage,
	getImageByPath,
	getImages,
	getPageByPath,
	getSite,
	getStory,
} from './dataAPI';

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

export async function loadPage(Astro: AstroGlobal, path: string): Promise<SitePage> {
	return await getPageByPath(path, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadContact(Astro: AstroGlobal): Promise<ContactConfig> {
	return await getContact({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadAbout(Astro: AstroGlobal): Promise<AboutConfig> {
	return await getAbout({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadStory(Astro: AstroGlobal): Promise<StoryResponse> {
	return await getStory({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
}

export async function loadImage(Astro: AstroGlobal, fileBase: string): Promise<ImageItem> {
	return await getImage(fileBase, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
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
