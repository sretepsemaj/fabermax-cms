import { apiFetch } from '../../../../lib/api';
import type { BaseOptions } from '../../../../lib/types';

import { getExportMedia, isExportSnapshotMode } from '../../../export/data';
import { normalizeMediaPublicItem } from '../../core/normalize';
import { artworkRoute } from '../../core/publicRoutes';
import type { ImageMediaItem, ImageMediaResponse } from '../core/types';


type GetFeaturedImagesOptions = BaseOptions & {
	limit?: number;
};

function imagePathFileName(path: string): string {
	const clean = String(path || '').split('?')[0] || '';
	return clean.split('/').filter(Boolean).pop() || clean;
}

export function mediaToImageMediaItem(input: unknown): ImageMediaItem {
	const media = normalizeMediaPublicItem(input);
	const file = media.file_key || imagePathFileName(media.file_path);
	const route = artworkRoute(media);
	const collection = route?.collection ?? media.collection;
	const slug = route?.slug ?? media.slug;
	const category = route?.category ?? media.category;

	return {
		id: media.id,
		file,
		webp: media.file_path,
		thumb: media.thumb_path || media.file_path,
		width: typeof media.width === 'number' ? media.width : null,
		slug,
		section: collection,
		collection,
		category,
		canonical_path: route
			? `/${encodeURIComponent(route.collection)}/${encodeURIComponent(route.category)}/${encodeURIComponent(route.slug)}`
			: null,
		updated_at: media.updated_at,
		title: media.title || null,
		description: media.description || null,
		alt_text: media.alt_text,
		price: media.price,
		size: media.size,
		detail_display_preset: media.detail_display_preset,
		tags: media.tags,
		materials: media.materials,
		is_featured: media.is_featured,
	};
}

export async function getFeaturedImages(options: GetFeaturedImagesOptions = {}): Promise<ImageMediaResponse> {
	if (isExportSnapshotMode()) {
		const limit = typeof options.limit === 'number' ? options.limit : undefined;
		const items = getExportMedia()
			.filter((item) => artworkRoute(item) !== null && item.is_featured)
			.sort((a, b) => a.sort_order - b.sort_order)
			.map(mediaToImageMediaItem);
		return typeof limit === 'number' ? items.slice(0, limit) : items;
	}

	const limit = typeof options.limit === 'number' ? options.limit : undefined;
	const qs = typeof limit === 'number' ? `?limit=${encodeURIComponent(String(limit))}` : '';

	const data = await apiFetch<{ items?: unknown[] }>(`/public/v1/media/featured${qs}`, {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items)
		? data.items.map(normalizeMediaPublicItem).filter((item) => artworkRoute(item) !== null).map(mediaToImageMediaItem)
		: [];
}

export async function getImages(options: BaseOptions = {}): Promise<ImageMediaResponse> {
	if (isExportSnapshotMode()) {
		return getExportMedia()
			.filter((item) => artworkRoute(item) !== null)
			.sort((a, b) => a.sort_order - b.sort_order)
			.map(mediaToImageMediaItem);
	}

	const data = await apiFetch<{ items?: unknown[] }>('/public/v1/media', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});

	return Array.isArray(data.items)
		? data.items.map(normalizeMediaPublicItem).filter((item) => artworkRoute(item) !== null).map(mediaToImageMediaItem)
		: [];
}

type GetCategoryImagesOptions = BaseOptions & {
	collection: string;
	category: string;
};

// The server lists at most this many pieces per request (public media endpoint).
const PAGE_SIZE = 100;

/**
 * Every piece of one category, in the site's order. The public list comes in
 * pages, so this asks page after page; asking once (as getImages does) gives
 * only the first 24 of the whole site.
 */
export async function getCategoryImages(options: GetCategoryImagesOptions): Promise<ImageMediaResponse> {
	const inCategory = (item: ImageMediaItem) =>
		String(item.collection || item.section || '') === options.collection && String(item.category || '') === options.category;
	if (isExportSnapshotMode()) {
		return (await getImages(options)).filter(inCategory);
	}
	const items: unknown[] = [];
	for (let offset = 0; ; offset += PAGE_SIZE) {
		const query = new URLSearchParams({
			collection: options.collection,
			category: options.category,
			limit: String(PAGE_SIZE),
			offset: String(offset),
		});
		const data = await apiFetch<{ items?: unknown[] }>(`/public/v1/media?${query}`, {
			apiBaseUrl: options.apiBaseUrl,
			headers: options.headers,
		});
		const page = Array.isArray(data.items) ? data.items : [];
		items.push(...page);
		if (page.length < PAGE_SIZE) break;
	}
	return items
		.map(normalizeMediaPublicItem)
		.filter((item) => artworkRoute(item) !== null)
		.map(mediaToImageMediaItem)
		.filter(inCategory);
}

type GetImageByPathOptions = GetCategoryImagesOptions & {
	slug: string;
};

export async function getImageByPath(options: GetImageByPathOptions): Promise<ImageMediaItem> {
	const items = await getCategoryImages(options);
	const match = items.find((item) => String(item.slug || '') === options.slug);
	if (!match) throw new Error('Image not found.');
	return match;
}
