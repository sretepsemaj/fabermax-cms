import type { CmsPage } from '../../pages/core/types';

export type MediaCollectionOption = {
	value: string;
	label: string;
	path: string;
};

// What a gallery page's address shows: /jewelry is collection "jewelry",
// /jewelry/necklaces only its category "necklaces".
export type MediaPathFilter = {
	collection: string;
	category: string;
};

function pathKey(segment: string | undefined): string {
	return String(segment || '').replace(/[^a-z0-9-]+/g, '-').replace(/-+/g, '-').replace(/^-|-$/g, '');
}

export function mediaFilterFromPath(path: string | null | undefined): MediaPathFilter {
	const segments = String(path || '')
		.trim()
		.toLowerCase()
		.split('/')
		.filter(Boolean);
	return { collection: pathKey(segments[0]), category: pathKey(segments[1]) };
}

export function mediaCollectionKeyFromPath(path: string | null | undefined): string {
	return mediaFilterFromPath(path).collection;
}

function uniqueOptions(options: MediaCollectionOption[]): MediaCollectionOption[] {
	const seen = new Set<string>();
	return options.filter((option) => {
		if (!option.value || seen.has(option.value)) return false;
		seen.add(option.value);
		return true;
	});
}

export function mediaCollectionOptionsFromPages(pages: CmsPage[]): MediaCollectionOption[] {
	return uniqueOptions(
		pages
			.filter((page) => String(page.template || '').trim().toLowerCase() === 'media')
			// A collection's own page names it before its category pages do.
			.sort((a, b) => Number(Boolean(mediaFilterFromPath(a.path).category)) - Number(Boolean(mediaFilterFromPath(b.path).category)))
			.map((page) => {
				const value = mediaCollectionKeyFromPath(page.path);
				return {
					value,
					label: String(page.title || value).trim() || value,
					path: page.path,
				};
			})
			.filter((option) => Boolean(option.value)),
	);
}

export type MediaCategoryOptions = Record<string, { value: string; label: string }[]>;

// Each collection's categories, for the Category dropdown: its category pages
// (/pastels/giclees is "giclees", named by the page title), then the categories
// its images already use. Keys are collection values.
export function mediaCategoryOptions(
	pages: CmsPage[],
	items: { collection?: string | null; category?: string | null }[] = [],
): MediaCategoryOptions {
	const options: MediaCategoryOptions = {};
	const add = (collection: string, value: string, label: string) => {
		if (!collection || !value) return;
		const list = (options[collection] ??= []);
		if (!list.some((option) => option.value === value)) list.push({ value, label });
	};
	for (const page of pages) {
		if (String(page.template || '').trim().toLowerCase() !== 'media') continue;
		const { collection, category } = mediaFilterFromPath(page.path);
		add(collection, category, String(page.title || category).trim() || category);
	}
	for (const item of items) {
		const category = String(item.category || '').trim();
		add(String(item.collection || '').trim(), category, category.replace(/[-_]+/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase()));
	}
	return options;
}
