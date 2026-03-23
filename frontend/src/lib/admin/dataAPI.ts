import { apiFetch } from '../api';
import type { AboutConfig, ImagesResponse, SiteConfig } from '../types';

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