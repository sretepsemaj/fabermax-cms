import type { SiteSettings } from './types';
import { asString, asNumber, asObject } from '../../../lib/normalize';


export function normalizeSiteSettings(input: unknown): SiteSettings {
	const data = asObject(input);
	const siteName = asString(data.siteName ?? data.site_name).trim() || 'My Site';
	const rawTheme = data.theme ?? data.theme_json ?? null;
	const theme =
		rawTheme && typeof rawTheme === 'object' && !Array.isArray(rawTheme)
			? (rawTheme as Record<string, unknown>)
			: null;

	return {
		id: asNumber(data.id) ?? 1,
		siteName,
		logoPath: asString(data.logoPath ?? data.logo_path),
		primaryFont: asString(data.primaryFont ?? data.primary_font) || null,
		headingFont: asString(data.headingFont ?? data.heading_font) || null,
		theme,
		defaultSeoTitle: asString(data.defaultSeoTitle ?? data.default_seo_title) || null,
		defaultSeoDescription:
			asString(data.defaultSeoDescription ?? data.default_seo_description) || null,
		footerText: asString(data.footerText ?? data.footer_text) || null,
	};
}