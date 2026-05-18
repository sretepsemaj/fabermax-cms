import type { AstroGlobal } from 'astro';

import { forwardCookieHeaders, getSsrApiBaseUrl } from '../../../../lib/ssr';
import { getAdminImage, getAdminImages } from './api';
import type { AdminAssetImageItem, AdminAssetImagesResponse } from '../../core/types';

export async function loadAdminImages(
	Astro: AstroGlobal,
	input: { asset_role?: string } = {},
): Promise<AdminAssetImagesResponse> {
	const data = await getAdminImages({
		asset_role: input.asset_role,
		apiBaseUrl: getSsrApiBaseUrl(Astro),
		headers: forwardCookieHeaders(Astro),
	});

	return Array.isArray(data) ? data : [];
}

export async function loadAdminImage(
	Astro: AstroGlobal,
	fileBase: string,
): Promise<AdminAssetImageItem> {
	return await getAdminImage(fileBase, {
		apiBaseUrl: getSsrApiBaseUrl(Astro),
		headers: forwardCookieHeaders(Astro),
	});
}
