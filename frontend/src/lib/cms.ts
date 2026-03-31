import type { SiteSettings } from './types';

export { deriveNavItemsFromCmsPages, normalizeCmsPage } from '../features/cms/core/normalize';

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

export function normalizeSiteSettings(input: unknown): SiteSettings {
	const data = asObject(input);
	const siteName = asString(data.siteName ?? data.site_name).trim() || 'My Site';
	return {
		id: asNumber(data.id) ?? 1,
		siteName,
		logoPath: asString(data.logoPath ?? data.logo_path),
		primaryFont: asString(data.primaryFont ?? data.primary_font) || null,
		headingFont: asString(data.headingFont ?? data.heading_font) || null,
		theme: (data.theme ?? data.theme_json ?? null) as Record<string, unknown> | unknown[] | null,
		defaultSeoTitle: asString(data.defaultSeoTitle ?? data.default_seo_title) || null,
		defaultSeoDescription: asString(data.defaultSeoDescription ?? data.default_seo_description) || null,
		footerText: asString(data.footerText ?? data.footer_text) || null,
	};
}
