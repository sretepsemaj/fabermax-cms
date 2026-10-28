import type { CmsPage } from '../core/types';

export type MenuParentChoice = {
	// The pages this page may sit under in the menu, by label.
	options: { id: number; label: string }[];
	// True when other pages sit under this one, so it must stay at the top.
	hasChildren: boolean;
};

/**
 * Where a page may go in the menu. The menu is one level deep, so a parent is
 * a top-level page, never Home or the page itself; the backend checks the same.
 */
export function menuParentChoice(page: CmsPage, pages: CmsPage[]): MenuParentChoice {
	const options = pages
		.filter((other) => other.id !== page.id && other.template !== 'home' && other.nav_parent_id == null)
		.sort((a, b) => (a.nav_order ?? Number.MAX_SAFE_INTEGER) - (b.nav_order ?? Number.MAX_SAFE_INTEGER) || a.path.localeCompare(b.path))
		.map((other) => ({ id: other.id, label: other.nav_label || other.title || other.path }));
	return { options, hasChildren: pages.some((other) => other.nav_parent_id === page.id) };
}
