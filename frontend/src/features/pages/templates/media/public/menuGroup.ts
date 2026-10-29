import type { CmsPage } from '../../../core/types';
import { mediaFilterFromPath, type MediaPathFilter } from '../../../../media/core/collections';

export type MediaMenuGroup = {
	// The page the others sit under in the menu, such as Jewelry.
	parent: CmsPage;
	// The parent, then the gallery pages under it, in menu order.
	pages: CmsPage[];
};

function inMenu(page: CmsPage): boolean {
	return page.published && page.show_in_nav;
}

function byMenuOrder(a: CmsPage, b: CmsPage): number {
	return (a.nav_order ?? Number.MAX_SAFE_INTEGER) - (b.nav_order ?? Number.MAX_SAFE_INTEGER) || a.path.localeCompare(b.path);
}

function galleriesUnder(parent: CmsPage, pages: CmsPage[]): CmsPage[] {
	return pages.filter((page) => page.nav_parent_id === parent.id && page.template === 'media' && inMenu(page)).sort(byMenuOrder);
}

/**
 * The menu group a gallery page belongs to, if any: the page itself when
 * gallery pages sit under it, else its menu parent when that has some.
 * The menu decides the group, so moving a page in the menu moves its button.
 */
export function mediaMenuGroup(page: CmsPage, pages: CmsPage[]): MediaMenuGroup | null {
	const own = galleriesUnder(page, pages);
	if (own.length > 0) return { parent: page, pages: [page, ...own] };

	const parent = pages.find((candidate) => candidate.id === page.nav_parent_id && inMenu(candidate));
	if (!parent) return null;
	const siblings = galleriesUnder(parent, pages);
	return siblings.length > 0 ? { parent, pages: [parent, ...siblings] } : null;
}

function covers(broad: MediaPathFilter, filter: MediaPathFilter): boolean {
	return filter.collection === broad.collection && (!broad.category || filter.category === broad.category);
}

/**
 * What a gallery page shows: its own collection or category, then, on a menu
 * parent, each page's under it. A filter another already covers is dropped,
 * so /jewelry over /jewelry/necklaces lists each piece once.
 */
export function mediaGroupFilters(page: CmsPage, group: MediaMenuGroup | null, own: MediaPathFilter): MediaPathFilter[] {
	if (!group || group.parent.id !== page.id) return [own];
	let filters: MediaPathFilter[] = [];
	const candidates = [own, ...group.pages.slice(1).map((member) => mediaFilterFromPath(member.path))];
	for (const filter of candidates.filter((candidate) => candidate.collection)) {
		if (filters.some((kept) => covers(kept, filter))) continue;
		filters = [...filters.filter((kept) => !covers(filter, kept)), filter];
	}
	return filters;
}
