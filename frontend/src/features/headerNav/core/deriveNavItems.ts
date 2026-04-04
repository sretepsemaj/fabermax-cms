import type { CmsPage } from '../../pages/core/types';
import type { NavItem } from '../../site/core/types';

export function deriveNavItemsFromCmsPages(pages: CmsPage[]): NavItem[] {
	return [...pages]
		.filter((page) => page.published && page.showInNav)
		.sort((a, b) => {
			const aOrder = typeof a.navOrder === 'number' ? a.navOrder : Number.MAX_SAFE_INTEGER;
			const bOrder = typeof b.navOrder === 'number' ? b.navOrder : Number.MAX_SAFE_INTEGER;

			if (aOrder !== bOrder) return aOrder - bOrder;
			return a.path.localeCompare(b.path);
		})
		.map((page) => ({
			key: page.path || String(page.id),
			enabled: true,
			label: page.navLabel || page.title || page.path,
			href: page.path || '/',
		}));
}