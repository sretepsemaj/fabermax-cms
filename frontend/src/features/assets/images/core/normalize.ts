import type { AssetItem } from '../../core/types';
import type { ImageAssetViewItem } from './types';
import { imageAssetPublicHref } from './paths';

function isImageAsset(item: AssetItem | null | undefined): item is AssetItem {
	return Boolean(item && item.asset_type === 'image');
}

export function toImageAssetViewItem(item: AssetItem): ImageAssetViewItem | null {
	if (!isImageAsset(item)) return null;

	return {
		file_key: item.file_key,
		title: item.title,
		description: item.description,
		price: item.price,
		collection: item.collection,
		category: item.category,
		slug: item.slug,
		file_path: item.file_path,
		thumb_path: item.thumb_path,
		public_href: imageAssetPublicHref(item),
		tags: Array.isArray(item.tags) ? item.tags : [],
		materials: Array.isArray(item.materials) ? item.materials : [],
	};
}

export function toImageAssetViewItems(items: AssetItem[]): ImageAssetViewItem[] {
	return (Array.isArray(items) ? items : [])
		.map((item) => toImageAssetViewItem(item))
		.filter((item): item is ImageAssetViewItem => Boolean(item));
}
