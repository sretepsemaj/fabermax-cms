import type { CmsPage } from './types';
import { asString, asNumber, asObject, asBoolean } from '../../../lib/normalize';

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
		content: (data.content ?? data.content_json ?? null) as
			| Record<string, unknown>
			| unknown[]
			| null,
		createdAt: asString(data.createdAt ?? data.created_at),
		updatedAt: asString(data.updatedAt ?? data.updated_at),
	};
}