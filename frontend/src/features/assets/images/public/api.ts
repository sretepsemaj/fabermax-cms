import { apiFetch } from '../../../../lib/api';
import type { BaseOptions } from '../../../../lib/types';

import { normalizeAssetItem } from '../../core/normalize';
import type { ImageAssetItem, ImageAssetsResponse } from '../core/types';


type GetFeaturedImagesOptions = BaseOptions & {
	limit?: number;
};

function imagePathFileName(path: string): string {
	const clean = String(path || '').split('?')[0] || '';
	return clean.split('/').filter(Boolean).pop() || clean;
}

export function assetToImageAssetItem(input: unknown): ImageAssetItem {
	const asset = normalizeAssetItem(input);
	const file = asset.file_key || imagePathFileName(asset.file_path);
	const collection = asset.collection || null;
	const slug = asset.slug || null;
	const category = asset.category || null;

	return {
		id: asset.id || asset.file_key,
		file,
		webp: asset.file_path,
		thumb: asset.thumb_path || asset.file_path,
		slug,
		section: collection,
		collection,
		category,
		canonical_path: collection && category && slug
			? `/${encodeURIComponent(collection)}/${encodeURIComponent(category)}/${encodeURIComponent(slug)}`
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

export async function getFeaturedImages(options: GetFeaturedImagesOptions = {}): Promise<ImageAssetsResponse> {
	const limit = typeof options.limit === 'number' ? options.limit : undefined;
	const qs = typeof limit === 'number' ? `?limit=${encodeURIComponent(String(limit))}` : '';

	const data = await apiFetch<{ items?: unknown[] }>(`/public/v1/assets/featured${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map(assetToImageAssetItem) : [];
}

export async function getImages(options: BaseOptions = {}): Promise<ImageAssetsResponse> {
	const data = await apiFetch<{ items?: unknown[] }>('/public/v1/assets', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items) ? data.items.map(assetToImageAssetItem) : [];
}

type GetImageByPathOptions = BaseOptions & {
	collection: string;
	category: string;
	slug: string;
};

export async function getImageByPath(options: GetImageByPathOptions): Promise<ImageAssetItem> {
	const items = await getImages({
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	const match = items.find((item) =>
		String(item.collection || item.section || '') === options.collection &&
		String(item.category || '') === options.category &&
		String(item.slug || '') === options.slug
	);
	if (!match) throw new Error('Image not found.');
	return match;
}
