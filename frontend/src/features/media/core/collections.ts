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
