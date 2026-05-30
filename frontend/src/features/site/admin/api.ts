import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types'
import { normalizeSiteSettings } from '../core/normalize';
import type { SiteSettings } from '../core/types';


export async function getAdminSite(options: BaseOptions = {}): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/admin/v1/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeSiteSettings(data);
}

export async function updateAdminSite(
	payload: Partial<SiteSettings>,
	options: BaseOptions = {}
): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/admin/v1/site', {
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

export async function patchAdminSite(
	payload: Partial<SiteSettings>,
	options: BaseOptions = {}
): Promise<SiteSettings> {
	const data = await apiFetch<unknown>('/admin/v1/site', {
		method: 'PATCH',
		body: JSON.stringify(payload),
		headers: {
			'Content-Type': 'application/json',
			...(options.headers ?? {}),
		},
		apiBaseUrl: options.apiBaseUrl,
	});

	return normalizeSiteSettings(data);
}
