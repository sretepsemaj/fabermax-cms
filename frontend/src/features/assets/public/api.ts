import { apiFetch } from '../../../lib/api';
import { normalizeAssetItem } from '../core/normalize';
import type { AssetLabels, AssetsResponse } from '../core/types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export type PublicAssetSort = 'sort_order' | 'newest' | 'title';

export type GetAssetsOptions = BaseOptions & {
	limit?: number;
	offset?: number;
	asset_role?: string;
	collection?: string;
	category?: string;
	featured?: boolean;
	sort?: PublicAssetSort;
};

function buildAssetsQuery(options: GetAssetsOptions): string {
	const params = new URLSearchParams();

	if (typeof options.limit === 'number') params.set('limit', String(options.limit));
	if (typeof options.offset === 'number') params.set('offset', String(options.offset));
	if (typeof options.asset_role === 'string' && options.asset_role.trim()) {
		params.set('asset_role', options.asset_role.trim());
	}
	if (typeof options.collection === 'string' && options.collection.trim()) {
		params.set('collection', options.collection.trim());
	}
	if (typeof options.category === 'string' && options.category.trim()) {
		params.set('category', options.category.trim());
	}
	if (typeof options.featured === 'boolean') params.set('featured', String(options.featured));
	if (typeof options.sort === 'string' && options.sort.trim()) {
		params.set('sort', options.sort.trim());
	}

	const query = params.toString();
	return query ? `?${query}` : '';
}

export async function getAssets(options: GetAssetsOptions = {}): Promise<AssetsResponse> {
	const qs = buildAssetsQuery(options);
	const data = await apiFetch<{ items?: unknown[] }>(`/public/v1/assets${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map((item) => normalizeAssetItem(item)) : [];
}

type GetFeaturedAssetsOptions = BaseOptions & {
	limit?: number;
};

export async function getFeaturedAssets(options: GetFeaturedAssetsOptions = {}): Promise<AssetsResponse> {
	const limit = typeof options.limit === 'number' ? options.limit : undefined;
	const qs = typeof limit === 'number' ? `?limit=${encodeURIComponent(String(limit))}` : '';

	const data = await apiFetch<{ items?: unknown[] }>(`/public/v1/assets/featured${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map((item) => normalizeAssetItem(item)) : [];
}

export async function getAssetLabels(
	options: Pick<GetAssetsOptions, 'apiBaseUrl' | 'headers' | 'asset_role'> = {},
): Promise<AssetLabels> {
	const params = new URLSearchParams();
	if (typeof options.asset_role === 'string' && options.asset_role.trim()) {
		params.set('asset_role', options.asset_role.trim());
	}

	const qs = params.toString();
	const data = await apiFetch<Partial<AssetLabels>>(`/public/v1/assets/labels${qs ? `?${qs}` : ''}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return {
		roles: Array.isArray(data.roles) ? data.roles : [],
		collections: Array.isArray(data.collections) ? data.collections : [],
		categories: Array.isArray(data.categories) ? data.categories : [],
	};
}
