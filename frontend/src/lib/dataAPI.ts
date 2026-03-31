import { apiFetch } from './api';
import { normalizeSiteSettings } from './cms';
import type {
	ImageItem,
	ImagesResponse,
	SiteConfig,
} from './types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

type GetFeaturedImagesOptions = BaseOptions & {
	limit?: number;
};

export async function getFeaturedImages(
	options: GetFeaturedImagesOptions = {},
): Promise<ImagesResponse> {
	const limit = typeof options.limit === 'number' ? options.limit : undefined;
	const qs = typeof limit === 'number' ? `?limit=${encodeURIComponent(String(limit))}` : '';

	return apiFetch<ImagesResponse>(`/images/featured${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getImages(options: BaseOptions = {}): Promise<ImagesResponse> {
	return apiFetch<ImagesResponse>('/images', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getImage(fileBase: string, options: BaseOptions = {}): Promise<ImageItem> {
	return apiFetch<ImageItem>(`/images/${encodeURIComponent(fileBase)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

type GetImageByPathOptions = BaseOptions & {
	section: string;
	category: string;
	slug: string;
};

export async function getImageByPath(options: GetImageByPathOptions): Promise<ImageItem> {
	return apiFetch<ImageItem>(
		`/images/path/${encodeURIComponent(options.section)}/${encodeURIComponent(options.category)}/${encodeURIComponent(options.slug)}`,
		{
			apiBaseUrl: options.apiBaseUrl,
			headers: options.headers,
		},
	);
}

export async function getSite(options: BaseOptions = {}): Promise<SiteConfig> {
	const data = await apiFetch<unknown>('/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	return {
		...normalizeSiteSettings(data),
		navItems: [],
	};
}
