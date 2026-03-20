import { apiFetch } from './api';
import type {
	AboutConfig,
	ContactConfig,
	ImageItem,
	ImagesResponse,
	SiteConfig,
	StoryResponse,
	UploadImageOptions,
} from './types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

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

type PatchImageOptions = BaseOptions & {
	fileBase: string;
	payload: Record<string, unknown>;
};

export async function patchImage(options: PatchImageOptions): Promise<ImageItem> {
	return apiFetch<ImageItem>(`/images/${encodeURIComponent(options.fileBase)}`, {
		apiBaseUrl: options.apiBaseUrl,
		method: 'PATCH',
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(options.payload),
	});
}

export async function deleteImage(fileBase: string, options: BaseOptions = {}): Promise<unknown> {
	return apiFetch(`/images/${encodeURIComponent(fileBase)}`, {
		apiBaseUrl: options.apiBaseUrl,
		method: 'DELETE',
		headers: options.headers,
		parseAs: 'json',
	});
}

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

	return apiFetch('/upload', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: options.headers,
		body: form,
	});
}

export async function replaceImage(
	fileBase: string,
	file: File,
	options: BaseOptions = {},
): Promise<ImageItem> {
	const form = new FormData();
	form.append('file', file);

	return apiFetch<ImageItem>(`/images/${encodeURIComponent(fileBase)}/replace`, {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: options.headers,
		body: form,
	});
}

export async function getContact(options: BaseOptions = {}): Promise<ContactConfig> {
	return apiFetch<ContactConfig>('/content/contact', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

type SaveContactOptions = BaseOptions & {
	model: ContactConfig;
};

export async function saveContact(options: SaveContactOptions): Promise<{ ok: true }> {
	return apiFetch<{ ok: true }>('/content/contact', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(options.model),
	});
}

export async function getStory(options: BaseOptions = {}): Promise<StoryResponse> {
	return apiFetch<StoryResponse>('/content/story', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

type SaveStoryOptions = BaseOptions & {
	items: StoryResponse;
};

export async function saveStory(options: SaveStoryOptions): Promise<{ ok: true }> {
	return apiFetch<{ ok: true }>('/content/story', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(options.items),
	});
}

export async function getAbout(options: BaseOptions = {}): Promise<AboutConfig> {
	return apiFetch<AboutConfig>('/content/about', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

type SaveAboutOptions = BaseOptions & {
	model: AboutConfig;
};

export async function saveAbout(options: SaveAboutOptions): Promise<{ ok: true }> {
	return apiFetch<{ ok: true }>('/content/about', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(options.model),
	});
}

export async function getSite(options: BaseOptions = {}): Promise<SiteConfig> {
	return apiFetch<SiteConfig>('/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

type SaveSiteOptions = BaseOptions & {
	model: SiteConfig;
};

export async function saveSite(options: SaveSiteOptions): Promise<{ ok: true }> {
	return apiFetch<{ ok: true }>('/content/site', {
		apiBaseUrl: options.apiBaseUrl,
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: JSON.stringify(options.model),
	});
}
