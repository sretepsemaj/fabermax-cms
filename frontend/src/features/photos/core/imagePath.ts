import type { ImageItem } from '../../../lib/types';

export function imageItemHref(item: ImageItem, options: { fallback?: string } = {}): string {
	const fallback = typeof options.fallback === 'string' ? options.fallback : '#';

	const canonicalPath = item?.canonicalPath ? String(item.canonicalPath) : '';
	if (canonicalPath) return canonicalPath;

	const slug = item?.slug ? String(item.slug) : '';
	const section = item?.section ? String(item.section) : '';
	const category = item?.category ? String(item.category) : '';
	if (slug && section && category) {
		return `/${encodeURIComponent(section)}/${encodeURIComponent(category)}/${encodeURIComponent(slug)}`;
	}

	return fallback;
}
