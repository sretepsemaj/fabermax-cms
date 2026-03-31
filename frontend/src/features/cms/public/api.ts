import { apiFetch } from '../../../lib/api';
import { normalizeCmsPage } from '../core/normalize';
import { normalizeCmsPagePath } from '../core/pagePaths';
import type { CmsPage } from '../core/types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function getCmsPages(options: BaseOptions = {}): Promise<CmsPage[]> {
	const data = await apiFetch<unknown[]>('/content/pages', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return Array.isArray(data) ? data.map((item) => normalizeCmsPage(item)) : [];
}

export async function getCmsPageByPath(path: string, options: BaseOptions = {}): Promise<CmsPage> {
	const qs = `?path=${encodeURIComponent(normalizeCmsPagePath(path))}`;
	const data = await apiFetch<unknown>(`/content/pages/by-path${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return normalizeCmsPage(data);
}
