import { apiFetch } from '../../../lib/api';
import { normalizeAssetItem } from '../core/normalize';
import type { AssetItem, AssetsResponse } from '../core/types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function getAdminAssets(options: BaseOptions = {}): Promise<AssetsResponse> {
	const data = await apiFetch<unknown>('/admin/assets', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data) ? data.map((item) => normalizeAssetItem(item)) : [];
}

export async function getAdminAsset(file_key: string, options: BaseOptions = {}): Promise<AssetItem> {
	const data = await apiFetch<unknown>(`/admin/assets/${encodeURIComponent(file_key)}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		parseAs: 'json',
	});

	return normalizeAssetItem(data);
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

	const data = await apiFetch<unknown>('/admin/assets/upload', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
		body: form,
		parseAs: 'json',
	});

	return normalizeAssetItem(data);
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

	const data = await apiFetch<unknown>(
		`/admin/assets/${encodeURIComponent(file_key)}/save`,
		{
			method: 'POST',
			apiBaseUrl: options.apiBaseUrl,
			headers: options.headers,
			body: form,
			parseAs: 'json',
		},
	);

	return normalizeAssetItem(data);
}

export async function deleteAdminAsset(file_key: string, options: BaseOptions = {}): Promise<void> {
	await apiFetch(`/admin/assets/${encodeURIComponent(file_key)}`, {
		method: 'DELETE',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}
