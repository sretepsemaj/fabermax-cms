import type { AstroGlobal } from 'astro';

import { getSsrApiBaseUrl } from '../../../lib/ssr';
import { getFeaturedImages, getImage, getImageByPath, getImages } from '../core/api';
import type { ImageItem, ImagesResponse } from '../core/types';


export async function loadImages(Astro: AstroGlobal): Promise<ImagesResponse> {
	const data = await getImages({ apiBaseUrl: getSsrApiBaseUrl(Astro) });
	return Array.isArray(data) ? data : [];
}

export async function loadFeaturedImages(
	Astro: AstroGlobal,
	options: { limit?: number } = {},
): Promise<ImagesResponse> {
	const data = await getFeaturedImages({ apiBaseUrl: getSsrApiBaseUrl(Astro), limit: options.limit });
	return Array.isArray(data) ? data : [];
}

export async function loadImage(Astro: AstroGlobal, fileBase: string): Promise<ImageItem> {
	return getImage(fileBase, { apiBaseUrl: getSsrApiBaseUrl(Astro) });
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
