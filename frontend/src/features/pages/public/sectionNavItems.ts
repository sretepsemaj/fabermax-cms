import type { CmsPage } from '../core/types';
import type { NavItem } from '../../headerNav/core/types';

/** Only explicit section navigation on a published homepage. Other pages
 * keep the existing page-menu behaviour; unpublished drafts never leak in. */
export function homeSectionNavItems(pages: CmsPage[]): NavItem[] {
	const home = pages.find(page => page.published && page.path === '/');
	const content = home?.content;
	if (!content || Array.isArray(content) || !Array.isArray(content.sections)) return [];
	return content.sections.flatMap(section => {
		if (section?.type !== 'slot_section') return [];
		const { anchor, nav_label } = section.settings ?? {};
		if (typeof anchor !== 'string' || typeof nav_label !== 'string' || !nav_label) return [];
		return [{ key: `home-section-${anchor}`, enabled: true, label: nav_label, href: `/#section-${anchor}` }];
	});
}
