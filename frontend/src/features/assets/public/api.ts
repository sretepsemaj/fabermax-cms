import { apiFetch } from '../../../lib/api';
import { normalizeAssetItem } from '../core/normalize';
import type { AssetsResponse } from '../core/types';

type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};

export async function getAssets(options: BaseOptions = {}): Promise<AssetsResponse> {
	const data = await apiFetch<{ items?: unknown[] }>('/public/v1/assets', {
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
