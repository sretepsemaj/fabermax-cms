import type { CmsPage } from './types';
import type { NavItem } from '../../site/core/types';

function asString(value: unknown): string {
	if (value == null) return '';
	return String(value);
}

function asNumber(value: unknown): number | null {
	if (typeof value === 'number' && Number.isFinite(value)) return value;
	if (typeof value === 'string' && value.trim()) {
		const parsed = Number(value);
		if (Number.isFinite(parsed)) return parsed;
	}
	return null;
}

function asBoolean(value: unknown, fallback = false): boolean {
	if (typeof value === 'boolean') return value;
	return fallback;
}

function asObject(value: unknown): Record<string, unknown> {
	if (value && typeof value === 'object' && !Array.isArray(value)) {
		return value as Record<string, unknown>;
	}
	return {};
}

export function normalizeCmsPage(input: unknown): CmsPage {
	const data = asObject(input);
	return {
		id: asNumber(data.id) ?? 0,
		title: asString(data.title),
		path: asString(data.path),
		template: asString(data.template),
		published: asBoolean(data.published, false),
		showInNav: asBoolean(data.showInNav ?? data.show_in_nav, false),
		navLabel: asString(data.navLabel ?? data.nav_label) || null,
		navOrder: asNumber(data.navOrder ?? data.nav_order),
		seoTitle: asString(data.seoTitle ?? data.seo_title) || null,
		seoDescription: asString(data.seoDescription ?? data.seo_description) || null,
		content: (data.content ?? data.content_json ?? null) as Record<string, unknown> | unknown[] | null,
		createdAt: asString(data.createdAt ?? data.created_at),
		updatedAt: asString(data.updatedAt ?? data.updated_at),
	};
}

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
