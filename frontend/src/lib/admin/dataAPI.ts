import { apiFetch } from '../api';
import type { AboutConfig, ContactConfig, ImagesResponse, SiteConfig, SitePage, StoryResponse } from '../types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function getAdminSite(options: BaseOptions = {}): Promise<SiteConfig> {
	return apiFetch<SiteConfig>('/admin/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminImages(options: BaseOptions = {}): Promise<ImagesResponse> {
	return apiFetch<ImagesResponse>('/admin/images', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminImage(fileBase: string, options: BaseOptions = {}): Promise<unknown> {
	return apiFetch(`/admin/images/${encodeURIComponent(fileBase)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		parseAs: 'json',
	});
}

export async function getAdminAbout(options: BaseOptions = {}): Promise<AboutConfig> {
	return apiFetch<AboutConfig>('/admin/content/about', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminStory(options: BaseOptions = {}): Promise<StoryResponse> {
	return apiFetch<StoryResponse>('/admin/content/story', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminContact(options: BaseOptions = {}): Promise<ContactConfig> {
	return apiFetch<ContactConfig>('/admin/content/contact', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAdminPages(options: BaseOptions = {}): Promise<SitePage[]> {
	return apiFetch<SitePage[]>('/admin/content/pages', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function saveAdminPage(page: Partial<SitePage> & { path: string }, options: BaseOptions = {}): Promise<SitePage> {
	return apiFetch<SitePage>('/admin/content/pages', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(page),
	});
}

export async function deleteAdminPage(path: string, options: BaseOptions = {}): Promise<{ ok: boolean }> {
	const qs = `?path=${encodeURIComponent(path)}`;
	return apiFetch<{ ok: boolean }>(`/admin/content/pages${qs}`, {
		method: 'DELETE',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}