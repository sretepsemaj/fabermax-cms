import type { CmsPage } from '../core/types';
import type { NavItem } from '../../headerNav/core/types';
import { homeSectionNavItems } from './sectionNavItems';

function byMenuOrder(a: CmsPage, b: CmsPage): number {
	const a_order = typeof a.nav_order === 'number' ? a.nav_order : Number.MAX_SAFE_INTEGER;
	const b_order = typeof b.nav_order === 'number' ? b.nav_order : Number.MAX_SAFE_INTEGER;

	if (a_order !== b_order) return a_order - b_order;

	return a.path.localeCompare(b.path);
}

function toNavItem(page: CmsPage): NavItem {
	return {
		key: page.path || String(page.id),
		enabled: true,
		label: page.nav_label || page.title || page.path,
		href: page.path || '/',
	};
}

/**
 * The menu from the site's pages: those published and shown in the menu, in
 * menu order. A page with a parent sits under it, one level deep; when the
 * parent is not in the menu itself, the page shows at the top level instead.
 */
export function deriveNavItemsFromCmsPages(pages: CmsPage[]): NavItem[] {
	const inMenu = pages.filter((page) => page.published && page.show_in_nav).sort(byMenuOrder);
	const topLevelIds = new Set(inMenu.filter((page) => page.nav_parent_id == null).map((page) => page.id));
	const isChild = (page: CmsPage) => page.nav_parent_id != null && topLevelIds.has(page.nav_parent_id);

	const pageItems = inMenu
		.filter((page) => !isChild(page))
		.map((page) => {
			const children = inMenu.filter((child) => child.nav_parent_id === page.id).map(toNavItem);
			return children.length > 0 ? { ...toNavItem(page), children } : toNavItem(page);
		});
	return [...homeSectionNavItems(pages), ...pageItems];
}
