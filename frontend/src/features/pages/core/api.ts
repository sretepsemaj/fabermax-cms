import { apiFetch } from '../../../lib/api';
import { normalizeSiteSettings } from '../../site/core/normalize';
import { normalizeCmsPage } from './normalize';
import type { CmsPage, CmsPageTemplateMetadata } from './types';
import type { AdminContentMediaListItem, AdminContentMediaUploadResponse } from './types';
import type { ImagesResponse } from '../../../features/photos/core/types';
import type { SiteSettings } from '../../../features/site/core/types';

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

export async function getAdminImages(options: BaseOptions = {}): Promise<ImagesResponse> {
	return apiFetch<ImagesResponse>('/admin/assets/', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminImage(file_key: string, options: BaseOptions = {}): Promise<unknown> {
	return apiFetch(`/admin/assets/${encodeURIComponent(file_key)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		parseAs: 'json',
	});
}

export async function getAdminPages(options: BaseOptions = {}): Promise<CmsPage[]> {
	const data = await apiFetch<unknown[]>('/admin/pages', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return Array.isArray(data) ? data.map((item) => normalizeCmsPage(item)) : [];
}

export async function getAdminPage(id: number, options: BaseOptions = {}): Promise<CmsPage> {
	const data = await apiFetch<unknown>(`/admin/pages/${encodeURIComponent(String(id))}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return normalizeCmsPage(data);
}

export async function getAdminPageTemplates(
	options: BaseOptions = {},
): Promise<CmsPageTemplateMetadata[]> {
	const data = await apiFetch<CmsPageTemplateMetadata[]>('/admin/page-templates', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return Array.isArray(data) ? data : [];
}

export async function getAdminPageTemplate(
	template: string,
	options: BaseOptions = {},
): Promise<CmsPageTemplateMetadata> {
	return apiFetch<CmsPageTemplateMetadata>(`/admin/page-templates/${encodeURIComponent(template)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function createAdminPage(
	page: Omit<CmsPage, 'id' | 'created_at' | 'updated_at'>,
	options: BaseOptions = {},
): Promise<CmsPage> {
	const data = await apiFetch<unknown>('/admin/pages', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(page),
	});
	return normalizeCmsPage(data);
}

export async function updateAdminPage(
	id: number,
	page: Record<string, unknown>,
	options: BaseOptions = {},
): Promise<CmsPage> {
	const data = await apiFetch<unknown>(`/admin/pages/${encodeURIComponent(String(id))}`, {
		method: 'PATCH',
		apiBaseUrl: options.apiBaseUrl,
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(page),
	});
	return normalizeCmsPage(data);
}

export async function deleteAdminPage(id: number, options: BaseOptions = {}): Promise<void> {
	await apiFetch(`/admin/pages/${encodeURIComponent(String(id))}`, {
		method: 'DELETE',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function listAdminContentMedia(
	input: { limit?: number; offset?: number; q?: string } = {},
	options: BaseOptions = {},
): Promise<AdminContentMediaListItem[]> {
	const limit = Number.isFinite(input.limit as number) ? Number(input.limit) : 24;
	const offset = Number.isFinite(input.offset as number) ? Number(input.offset) : 0;
	const params = new URLSearchParams();

	params.set('limit', String(limit));
	params.set('offset', String(offset));

	if (typeof input.q === 'string' && input.q.trim()) {
		params.set('q', input.q.trim());
	}

	const data = await apiFetch<unknown>(`/admin/content-media?${params.toString()}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data) ? (data as AdminContentMediaListItem[]) : [];
}

export async function uploadAdminContentMedia(
	file: File,
	input: { title?: string } = {},
	options: BaseOptions = {},
): Promise<AdminContentMediaUploadResponse> {
	const form = new FormData();
	const title =
		typeof input.title === 'string' && input.title.trim()
			? input.title.trim()
			: file.name.replace(/\.[^.]+$/, '');

	form.append('file', file);
	form.append('title', title);

	return apiFetch<AdminContentMediaUploadResponse>('/admin/content-media/upload', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		body: form,
		parseAs: 'json',
	});
}