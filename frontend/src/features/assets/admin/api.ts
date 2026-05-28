import { apiFetch } from '../../../lib/api';
import { normalizeAssetItem } from '../core/normalize';
import type {
	AdminAssetImageItem,
	AdminAssetImagesResponse,
	AdminContentMediaListItem,
	AdminContentMediaUploadResponse,
	AssetItem,
	AssetLabels,
	AssetsResponse,
} from '../core/types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

function assetToAdminImageItem(input: unknown): AdminAssetImageItem {
	const asset = normalizeAssetItem(input);
	const section = asset.collection || null;
	const category = asset.category || null;
	const slug = asset.slug || null;

	return {
		id: asset.id || asset.file_key,
		file: asset.file_key,
		webp: asset.file_path,
		thumb: asset.thumb_path || asset.file_path,
		slug,
		section,
		collection: asset.collection,
		category,
		asset_role: asset.asset_role,
		canonical_path: section && category && slug
			? `/${encodeURIComponent(section)}/${encodeURIComponent(category)}/${encodeURIComponent(slug)}`
			: null,
		updated_at: asset.updated_at,
		title: asset.title,
		description: asset.description,
		price: asset.price,
		tags: asset.tags,
		materials: asset.materials,
		is_published: asset.status === 'published',
		is_featured: asset.is_featured,
	};
}

function assetToContentMediaItem(input: unknown): AdminContentMediaListItem {
	const asset = normalizeAssetItem(input);

	return {
		id: Number(asset.id) || 0,
		file_key: asset.file_key,
		title: asset.title || asset.file_key,
		description: asset.description || '',
		webp_path: asset.file_path,
		thumb_path: asset.thumb_path || asset.file_path,
		created_at: asset.created_at || undefined,
		updated_at: asset.updated_at || undefined,
	};
}

export async function getAdminAssets(
	options: BaseOptions & { asset_role?: string } = {},
): Promise<AssetsResponse> {
	const params = new URLSearchParams();
	if (typeof options.asset_role === 'string' && options.asset_role.trim()) {
		params.set('asset_role', options.asset_role.trim());
	}

	const qs = params.toString();
	const data = await apiFetch<{ items?: unknown[] }>(`/admin/v1/assets${qs ? `?${qs}` : ''}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map((item) => normalizeAssetItem(item)) : [];
}

export async function getAdminImages(
	options: BaseOptions & { asset_role?: string } = {},
): Promise<AdminAssetImagesResponse> {
	const params = new URLSearchParams();
	if (typeof options.asset_role === 'string' && options.asset_role.trim()) {
		params.set('asset_role', options.asset_role.trim());
	}

	const qs = params.toString();
	const data = await apiFetch<{ items?: unknown[] }>(`/admin/v1/assets${qs ? `?${qs}` : ''}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map(assetToAdminImageItem) : [];
}

export async function getAdminAssetLabels(
	options: BaseOptions & { asset_role?: string } = {},
): Promise<AssetLabels> {
	const params = new URLSearchParams();
	if (typeof options.asset_role === 'string' && options.asset_role.trim()) {
		params.set('asset_role', options.asset_role.trim());
	}

	const qs = params.toString();
	const data = await apiFetch<Partial<AssetLabels>>(`/admin/v1/assets/labels${qs ? `?${qs}` : ''}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return {
		roles: Array.isArray(data.roles) ? data.roles : [],
		collections: Array.isArray(data.collections) ? data.collections : [],
		categories: Array.isArray(data.categories) ? data.categories : [],
	};
}

export async function getAdminAsset(file_key: string, options: BaseOptions = {}): Promise<AssetItem> {
	const data = await apiFetch<{ asset?: unknown }>(`/admin/v1/assets/${encodeURIComponent(file_key)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		parseAs: 'json',
	});

	return normalizeAssetItem(data.asset);
}

export async function getAdminImage(file_key: string, options: BaseOptions = {}): Promise<AdminAssetImageItem> {
	const data = await apiFetch<{ asset?: unknown }>(`/admin/v1/assets/${encodeURIComponent(file_key)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		parseAs: 'json',
	});

	return assetToAdminImageItem(data.asset);
}

export async function uploadAdminAsset(
	file: File,
	input: {
		asset_type?: string;
		asset_role?: string;
		status?: string;
		title?: string;
		description?: string;
		collection?: string;
		category?: string;
		slug?: string;
		price?: string;
		tags?: string;
		materials?: string;
		is_featured?: boolean;
		sort_order?: number;
	} = {},
	options: BaseOptions = {},
): Promise<AssetItem> {
	const form = new FormData();
	form.append('file', file);

	if (typeof input.asset_type === 'string') form.append('asset_type', input.asset_type);
	if (typeof input.asset_role === 'string') form.append('asset_role', input.asset_role);
	if (typeof input.status === 'string') form.append('status', input.status);
	if (typeof input.title === 'string') form.append('title', input.title);
	if (typeof input.description === 'string') form.append('description', input.description);
	if (typeof input.collection === 'string') form.append('collection', input.collection);
	if (typeof input.category === 'string') form.append('category', input.category);
	if (typeof input.slug === 'string') form.append('slug', input.slug);
	if (typeof input.price === 'string') form.append('price', input.price);
	if (typeof input.tags === 'string') form.append('tags', input.tags);
	if (typeof input.materials === 'string') form.append('materials', input.materials);
	if (typeof input.is_featured === 'boolean') form.append('is_featured', String(input.is_featured));
	if (typeof input.sort_order === 'number') form.append('sort_order', String(input.sort_order));

	const data = await apiFetch<{ asset?: unknown }>('/admin/v1/assets/upload', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		body: form,
		parseAs: 'json',
	});

	return normalizeAssetItem(data.asset);
}

export async function saveAdminAsset(
	file_key: string,
	input: {
		asset_type?: string;
		asset_role?: string;
		status?: string;
		is_featured?: boolean;
		title?: string;
		description?: string;
		price?: string;
		collection?: string;
		category?: string;
		slug?: string;
		sort_order?: number;
		tags?: string;
		materials?: string;
		replace_file?: File;
	} = {},
	options: BaseOptions = {},
): Promise<AssetItem> {
	const form = new FormData();

	if (typeof input.asset_type === 'string') form.append('asset_type', input.asset_type);
	if (typeof input.asset_role === 'string') form.append('asset_role', input.asset_role);
	if (typeof input.status === 'string') form.append('status', input.status);
	if (typeof input.is_featured === 'boolean') form.append('is_featured', String(input.is_featured));
	if (typeof input.title === 'string') form.append('title', input.title);
	if (typeof input.description === 'string') form.append('description', input.description);
	if (typeof input.price === 'string') form.append('price', input.price);
	if (typeof input.collection === 'string') form.append('collection', input.collection);
	if (typeof input.category === 'string') form.append('category', input.category);
	if (typeof input.slug === 'string') form.append('slug', input.slug);
	if (typeof input.sort_order === 'number') form.append('sort_order', String(input.sort_order));
	if (typeof input.tags === 'string') form.append('tags', input.tags);
	if (typeof input.materials === 'string') form.append('materials', input.materials);
	if (input.replace_file instanceof File) form.append('file', input.replace_file);

	const data = await apiFetch<{ asset?: unknown }>(
		`/admin/v1/assets/${encodeURIComponent(file_key)}/save`,
		{
			method: 'POST',
			apiBaseUrl: options.apiBaseUrl,
			headers: options.headers,
			body: form,
			parseAs: 'json',
		},
	);

	return normalizeAssetItem(data.asset);
}

export async function deleteAdminAsset(file_key: string, options: BaseOptions = {}): Promise<void> {
	await apiFetch(`/admin/v1/assets/${encodeURIComponent(file_key)}`, {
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

	const data = await apiFetch<{ items?: unknown[] }>(`/admin/v1/assets?${params.toString()}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map(assetToContentMediaItem) : [];
}

export async function uploadAdminContentMedia(
	file: File,
	input: { title?: string } = {},
	options: BaseOptions = {},
): Promise<AdminContentMediaUploadResponse> {
	const asset = await uploadAdminAsset(file, {
		asset_type: 'image',
		asset_role: 'inventory_image',
		status: 'published',
		title: typeof input.title === 'string' && input.title.trim()
			? input.title.trim()
			: file.name.replace(/\.[^.]+$/, ''),
	}, options);

	return assetToContentMediaItem(asset);
}
