import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';

import { normalizeCmsPage } from '../core/normalize';
import type { CmsPage } from '../core/types';

import type { AdminPage, AdminPageListItem } from './types';

function normalizeAdminPage(item: unknown): AdminPage {
	return {
		...normalizeCmsPage(item),
		seo_unchecked: typeof item === 'object' && item !== null && 'seo_unchecked' in item && item.seo_unchecked === true,
	};
}

export async function getAdminPages(options: BaseOptions = {}): Promise<AdminPageListItem[]> {
	const data = await apiFetch<{ items?: unknown[] }>('/admin/v1/pages', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	if (!Array.isArray(data.items)) throw new Error('Could not load pages.');
	return data.items.map(normalizeAdminPage);
}

export async function getAdminPage(id: number, options: BaseOptions = {}): Promise<AdminPage> {
	const data = await apiFetch<{ page?: unknown }>(`/admin/v1/pages/${encodeURIComponent(String(id))}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return normalizeAdminPage(data.page);
}

/** The page as it would look with this content, checked as a save would be; nothing is saved. */
export async function previewAdminPage(id: number, content: unknown, options: BaseOptions = {}): Promise<CmsPage> {
	const data = await apiFetch<{ page?: unknown }>(`/admin/v1/pages/${encodeURIComponent(String(id))}/preview`, {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: { ...(options.headers || {}), 'Content-Type': 'application/json' },
		body: JSON.stringify({ content }),
	});

	return normalizeCmsPage(data.page);
}

export async function createAdminPage(
	page: Omit<CmsPage, 'id' | 'created_at' | 'updated_at'>,
	options: BaseOptions = {},
): Promise<CmsPage> {
	const data = await apiFetch<{ page?: unknown }>('/admin/v1/pages', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(page),
	});

	return normalizeCmsPage(data.page);
}

export async function updateAdminPage(
	id: number,
	page: Record<string, unknown>,
	options: BaseOptions = {},
): Promise<CmsPage> {
	const data = await apiFetch<{ page?: unknown }>(`/admin/v1/pages/${encodeURIComponent(String(id))}`, {
		method: 'PATCH',
		apiBaseUrl: options.apiBaseUrl,
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(page),
	});

	return normalizeCmsPage(data.page);
}

export async function deleteAdminPage(id: number, options: BaseOptions = {}): Promise<void> {
	await apiFetch(`/admin/v1/pages/${encodeURIComponent(String(id))}`, {
		method: 'DELETE',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}
