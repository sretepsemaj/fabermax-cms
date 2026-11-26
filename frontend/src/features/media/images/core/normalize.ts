import type { MediaPublicItem } from '../../core/types';
import type { ImageMediaViewItem } from './types';
import { imageMediaPublicHref } from './paths';

function isImageMedia(item: MediaPublicItem | null | undefined): item is MediaPublicItem {
	return Boolean(item && item.media_type === 'image');
}

export function toImageMediaViewItem(item: MediaPublicItem): ImageMediaViewItem | null {
	if (!isImageMedia(item)) return null;

	return {
		file_key: item.file_key,
		title: item.title || null,
		description: item.description || null,
		alt_text: item.alt_text,
		price: item.price,
		size: item.size,
		detail_display_preset: item.detail_display_preset,
		collection: item.collection,
		category: item.category,
		slug: item.slug,
		file_path: item.file_path,
		thumb_path: item.thumb_path,
		width: typeof item.width === 'number' ? item.width : null,
		public_href: imageMediaPublicHref(item),
		tags: Array.isArray(item.tags) ? item.tags : [],
		materials: Array.isArray(item.materials) ? item.materials : [],
	};
}

export function toImageMediaViewItems(items: MediaPublicItem[]): ImageMediaViewItem[] {
	return (Array.isArray(items) ? items : [])
		.map((item) => toImageMediaViewItem(item))
		.filter((item): item is ImageMediaViewItem => Boolean(item));
}
