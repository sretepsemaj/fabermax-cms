import type { ImageItem } from './types';

export function imageItemHref(item: ImageItem, options: { fallback?: string } = {}): string {
	const fallback = typeof options.fallback === 'string' ? options.fallback : '#';

	if (item?.canonical_path) return String(item.canonical_path);

	const slug = item?.slug ? String(item.slug) : '';
	const section = item?.section ? String(item.section) : '';
	const category = item?.category ? String(item.category) : '';
	if (slug && section && category) {
		return `/${encodeURIComponent(section)}/${encodeURIComponent(category)}/${encodeURIComponent(slug)}`;
	}

	return fallback;
}
