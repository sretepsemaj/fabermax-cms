import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';
import { normalizeSiteConfig as normalizeConfig } from '../core/normalize';
// Admin forms retain stored legacy choices; public Classic normalization is unchanged.
const normalizeSiteConfig = (input: unknown) => normalizeConfig(input, true);
import type { ReadyPalette, SiteConfig, SiteConfigReplacePayload } from '../core/types';

export async function getAdminSiteConfig(options: BaseOptions = {}): Promise<SiteConfig> {
	const data = await apiFetch<unknown>('/admin/v1/site-config', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeSiteConfig(data);
}

export async function updateAdminSiteConfig(
	payload: SiteConfigReplacePayload,
	options: BaseOptions = {},
): Promise<SiteConfig> {
	const data = await apiFetch<unknown>('/admin/v1/site-config', {
		method: 'PUT',
		body: JSON.stringify(payload),
		headers: {
			'Content-Type': 'application/json',
			...(options.headers ?? {}),
		},
		apiBaseUrl: options.apiBaseUrl,
	});

	return normalizeSiteConfig(data);
}

export async function patchAdminSiteConfig(
	payload: Partial<SiteConfigReplacePayload>,
	options: BaseOptions & Pick<RequestInit, 'keepalive'> = {},
): Promise<SiteConfig> {
	const data = await apiFetch<unknown>('/admin/v1/site-config', {
		method: 'PATCH',
		keepalive: options.keepalive,
		body: JSON.stringify(payload),
		headers: {
			'Content-Type': 'application/json',
			...(options.headers ?? {}),
		},
		apiBaseUrl: options.apiBaseUrl,
	});

	return normalizeSiteConfig(data);
}

/** Hand-made palettes to start from, each as it would be stored. */
export async function getAdminReadyPalettes(options: BaseOptions = {}): Promise<ReadyPalette[]> {
	const data = await apiFetch<unknown>('/admin/v1/site-config/palettes', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return Array.isArray(data) ? (data as ReadyPalette[]) : [];
}

/** The site's style guide: its look and voice in a few sentences, admin only. */
export async function getAdminStyleGuide(options: BaseOptions = {}): Promise<string> {
	const data = await apiFetch<{ style_guide?: { style_guide?: string } }>('/admin/v1/site-config/style-guide', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return data.style_guide?.style_guide ?? '';
}

export async function putAdminStyleGuide(text: string, options: BaseOptions = {}): Promise<string> {
	const data = await apiFetch<{ style_guide?: { style_guide?: string } }>('/admin/v1/site-config/style-guide', {
		method: 'PUT',
		body: JSON.stringify({ style_guide: text }),
		headers: { 'Content-Type': 'application/json', ...(options.headers ?? {}) },
		apiBaseUrl: options.apiBaseUrl,
	});
	return data.style_guide?.style_guide ?? '';
}
