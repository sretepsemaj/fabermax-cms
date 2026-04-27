import type { SiteSettings } from './types';
import { asString, asNumber, asObject } from '../../../lib/normalize';

export function normalizeSiteSettings(input: unknown): SiteSettings {
	const data = asObject(input);

	const site_name = asString(data.site_name).trim() || 'My Site';

	const rawTheme = data.theme ?? null;
	const theme =
		rawTheme && typeof rawTheme === 'object' && !Array.isArray(rawTheme)
			? (rawTheme as Record<string, unknown>)
			: null;

	return {
		id: asNumber(data.id) ?? 1,
		site_name,
		site_name_font: asString(data.site_name_font) || null,
		logo_path: asString(data.logo_path),
		primary_font: asString(data.primary_font) || null,
		theme,
		default_seo_title: asString(data.default_seo_title) || null,
		default_seo_description: asString(data.default_seo_description) || null,
	};
}