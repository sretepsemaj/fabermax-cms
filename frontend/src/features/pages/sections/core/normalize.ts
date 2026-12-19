import { PAGE_SECTIONS_SCHEMA, type PageSection, type PageSectionsContent } from './types';

function asObject(value: unknown): Record<string, unknown> {
	return value && typeof value === 'object' && !Array.isArray(value)
		? value as Record<string, unknown>
		: {};
}

function asString(value: unknown, fallback = ''): string {
	if (value == null) return fallback;
	return String(value).trim() || fallback;
}

export function createPageSectionId(): string {
	const random = Math.random().toString(36).slice(2, 10);
	return `sec_${random}`;
}

export function isPageSectionsContent(value: unknown): value is PageSectionsContent {
	const raw = asObject(value);
	return raw.schema === PAGE_SECTIONS_SCHEMA && Array.isArray(raw.sections);
}

export function normalizePageSection(value: unknown): PageSection | null {
	const raw = asObject(value);
	const type = asString(raw.type);
	if (!type) return null;

	return {
		id: asString(raw.id, createPageSectionId()),
		type,
		layout: asString(raw.layout, type),
		content: asObject(raw.content),
		...('settings' in raw ? { settings: asObject(raw.settings) } : {}),
	};
}

/** Preserve the supplied title choice through action-route normalization. @clause DES-CNT-3, DES-TTL-1 */
export function normalizePageSectionsContent(value: unknown): PageSectionsContent {
	const raw = asObject(value);
	const split = raw.picture_split;
	if ('picture_split' in raw && split !== 'picture_larger' && split !== 'half') {
		throw new Error('Invalid pictures and words setting');
	}
	const rawSections = Array.isArray(raw.sections) ? raw.sections : [];
	return {
		schema: PAGE_SECTIONS_SCHEMA,
		...(typeof raw.show_page_header === 'boolean' ? { show_page_header: raw.show_page_header } : {}),
		...(split === 'picture_larger' || split === 'half' ? { picture_split: split } : {}),
		sections: rawSections
			.map((section) => normalizePageSection(section))
			.filter((section): section is PageSection => Boolean(section)),
	};
}
