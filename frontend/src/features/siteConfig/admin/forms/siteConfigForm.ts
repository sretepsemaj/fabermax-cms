import { normalizeHexColor } from '../../../../lib/cssColor';
import type { SiteConfig, SiteTheme } from '../../core/types';
import {
	SITE_THEME_COLOR_KEYS,
	SITE_THEME_LAYOUT_KEYS,
	SITE_THEME_RADIUS_KEYS,
	type SiteThemeColorKey,
	type SiteThemeLayoutKey,
	type SiteThemeRadiusKey,
} from './themeFields';

function readTrimmed(form: FormData, name: string): string {
	return String(form.get(name) || '').trim();
}

function readOptionalString(form: FormData, name: string): string | null {
	const value = readTrimmed(form, name);
	return value ? value : null;
}

function readThemeGroup<Key extends string>(
	form: FormData,
	prefix: string,
	keys: readonly Key[],
	normalizeValue: (value: string) => string | null = (value) => value,
): Partial<Record<Key, string>> | null {
	const values: Partial<Record<Key, string>> = {};
	let hasValue = false;

	keys.forEach((key) => {
		const value = readOptionalString(form, `${prefix}_${key}`);
		if (value) {
			const normalized = normalizeValue(value);
			if (normalized) {
				values[key] = normalized;
				hasValue = true;
			}
		}
	});

	return hasValue ? values : null;
}

function parseSiteThemeForm(form: FormData): SiteTheme {
	return {
		preset_key: readOptionalString(form, 'theme_preset_key'),
		primary_font: readOptionalString(form, 'primary_font'),
		colors: readThemeGroup<SiteThemeColorKey>(form, 'theme_colors', SITE_THEME_COLOR_KEYS, normalizeHexColor),
		layout: readThemeGroup<SiteThemeLayoutKey>(form, 'theme_layout', SITE_THEME_LAYOUT_KEYS),
		radius: readThemeGroup<SiteThemeRadiusKey>(form, 'theme_radius', SITE_THEME_RADIUS_KEYS),
	};
}

export function parseSiteConfigForm(form: FormData): SiteConfig {
	const siteName = readTrimmed(form, 'site_name') || 'My Site';

	return {
		id: 1,
		identity: {
			site_name: siteName,
			logo_path: readOptionalString(form, 'logo_path'),
			logo_alt_text: readOptionalString(form, 'logo_alt_text') || siteName,
		},
		brand: {
			site_name_font: readOptionalString(form, 'site_name_font'),
		},
		theme: parseSiteThemeForm(form),
		seo_defaults: {
			title: readOptionalString(form, 'default_seo_title'),
			description: readOptionalString(form, 'default_seo_description'),
		},
	};
}
