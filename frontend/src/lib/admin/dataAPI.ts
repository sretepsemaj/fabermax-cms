import { apiFetch } from '../api';
import type { ImagesResponse, SiteConfig, UploadImageOptions } from '../types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function uploadImage(options: BaseOptions & UploadImageOptions): Promise<{
	id: string;
	file: string;
	webp: string;
	thumb: string;
	meta: string | null;
}> {
	const form = new FormData();
	form.append('file', options.file);
	if (options.title != null) form.append('title', options.title);
	if (options.description != null) form.append('description', options.description);
	if (options.price != null) form.append('price', options.price);
	if (options.category != null) form.append('category', options.category);
	if (options.tags != null) form.append('tags', options.tags);
	if (options.materials != null) form.append('materials', options.materials);
	form.append('isPublished', options.isPublished === false ? 'false' : 'true');
	form.append('isFeatured', options.isFeatured ? 'true' : 'false');

	return apiFetch('/admin/upload', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: options.headers,
		body: form,
	});
}

export async function getAdminImages(options: BaseOptions = {}): Promise<ImagesResponse> {
	return apiFetch<ImagesResponse>('/admin/images', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminSite(options: BaseOptions = {}): Promise<SiteConfig> {
	return apiFetch<SiteConfig>('/admin/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

type SaveAdminSiteOptions = BaseOptions & {
	model: SiteConfig;
};

export async function saveAdminSite(options: SaveAdminSiteOptions): Promise<{ ok: true }> {
	return apiFetch<{ ok: true }>('/admin/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(options.model),
	});
}
