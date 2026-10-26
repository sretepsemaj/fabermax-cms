import type { AdminHeaderNavSettings, HeaderNavInheritedField, HeaderNavSettings } from './types';

export const HEADER_NAV_INHERITED_FIELDS: readonly HeaderNavInheritedField[] = [
	'background_color',
	'brand_font_color',
	'nav_font_family',
	'nav_font_color',
	'nav_hover_color',
	'border_color',
];

/** Effective values for rendering: the header's own value, else the theme value. */
export function resolveHeaderNavSettings(settings: AdminHeaderNavSettings): HeaderNavSettings {
	const { inherited, ...own } = settings;
	const effective: HeaderNavSettings = { ...own };
	for (const field of HEADER_NAV_INHERITED_FIELDS) {
		effective[field] = own[field] ?? inherited[field];
	}
	return effective;
}
