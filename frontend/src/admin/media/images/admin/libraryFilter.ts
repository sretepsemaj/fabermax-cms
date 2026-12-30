// The Library's filters, from the address: gallery page, category and words to search for.
// Used for (media_role) is asked of the API; the rest narrows the list it returns.
import type { AdminMediaImageItem } from '../../core/types';

export type LibraryFilters = { q: string; collection: string; category: string };

export function libraryFiltersFromUrl(url: URL): LibraryFilters {
	const read = (name: string) => url.searchParams.get(name)?.trim() ?? '';
	return { q: read('q'), collection: read('collection'), category: read('category') };
}

function searchText(item: AdminMediaImageItem): string {
	return [
		item.title,
		item.description,
		item.file,
		item.media_role,
		item.collection,
		item.category,
		item.price,
		Array.isArray(item.tags) ? item.tags.join(', ') : '',
		Array.isArray(item.materials) ? item.materials.join(', ') : '',
		item.canonical_path,
	].filter(Boolean).join(' ').toLowerCase();
}

export function filterLibrary(items: AdminMediaImageItem[], filters: LibraryFilters): AdminMediaImageItem[] {
	const q = filters.q.toLowerCase();
	return items.filter((item) =>
		(!filters.collection || (item.collection ?? item.section ?? '') === filters.collection)
		&& (!filters.category || (item.category ?? '') === filters.category)
		&& (!q || searchText(item).includes(q)));
}
