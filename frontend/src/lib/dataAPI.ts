import { apiFetch } from './api';
import type {
	AboutConfig,
	ContactConfig,
	ImageItem,
	ImagesResponse,
	SitePage,
	SiteConfig,
	StoryResponse,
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

export async function getContact(options: BaseOptions = {}): Promise<ContactConfig> {
	return apiFetch<ContactConfig>('/content/contact', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getStory(options: BaseOptions = {}): Promise<StoryResponse> {
	return apiFetch<StoryResponse>('/content/story', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getAbout(options: BaseOptions = {}): Promise<AboutConfig> {
	return apiFetch<AboutConfig>('/content/about', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getSite(options: BaseOptions = {}): Promise<SiteConfig> {
	return apiFetch<SiteConfig>('/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function getPageByPath(path: string, options: BaseOptions = {}): Promise<SitePage> {
	const qs = `?path=${encodeURIComponent(path)}`;
	return apiFetch<SitePage>(`/content/page${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}
