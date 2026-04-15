import { apiFetch } from '../../../lib/api';
import { normalizeSiteSettings } from '../core/normalize';
import type { SiteSettings } from '../core/types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function getAdminSite(options: BaseOptions = {}): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/admin/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeSiteSettings(data);
}

export async function updateAdminSite(
	payload: Partial<SiteSettings>,
	options: BaseOptions = {}
): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/admin/site', {
		method: 'POST',
		body: JSON.stringify(payload),
		headers: {
			'Content-Type': 'application/json',
			...(options.headers ?? {}),
		},
		apiBaseUrl: options.apiBaseUrl,
	});

	return normalizeSiteSettings(data);
}