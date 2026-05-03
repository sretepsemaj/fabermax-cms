import type { AssetItem } from '../../core/types';

function safeSegment(value: string): string {
	return encodeURIComponent(value.trim());
}

export function imageAssetPublicHref(
	item: Pick<AssetItem, 'collection' | 'category' | 'slug'>,
): string | null {
	const collection = typeof item.collection === 'string' ? item.collection.trim() : '';
	const category = typeof item.category === 'string' ? item.category.trim() : '';
	const slug = typeof item.slug === 'string' ? item.slug.trim() : '';

	if (!collection || !category || !slug) return null;
	return `/${safeSegment(collection)}/${safeSegment(category)}/${safeSegment(slug)}`;
}
