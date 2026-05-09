import { normalizeHexColor } from '../../../../lib/cssColor';
import type { SiteTheme } from '../../core/types';
import {
	SITE_THEME_COLOR_KEYS,
	SITE_THEME_LAYOUT_KEYS,
	SITE_THEME_RADIUS_KEYS,
	type SiteThemeColorKey,
	type SiteThemeLayoutKey,
	type SiteThemeRadiusKey,
} from './themeFields';

export type SiteSettingsUpdatePayload = {
	site_name: string;
	site_name_font: string | null;
	logo_path: string | null;
	primary_font: string | null;
	theme: SiteTheme | null;
	default_seo_title: string | null;
	default_seo_description: string | null;
};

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

function parseSiteThemeForm(form: FormData): SiteTheme | null {
	const colors = readThemeGroup<SiteThemeColorKey>(form, 'theme_colors', SITE_THEME_COLOR_KEYS, normalizeHexColor);
	const layout = readThemeGroup<SiteThemeLayoutKey>(form, 'theme_layout', SITE_THEME_LAYOUT_KEYS);
	const radius = readThemeGroup<SiteThemeRadiusKey>(form, 'theme_radius', SITE_THEME_RADIUS_KEYS);

	if (!colors && !layout && !radius) return null;

	return {
		colors,
		layout,
		radius,
	};
}

export function parseSiteSettingsForm(form: FormData): SiteSettingsUpdatePayload {
	return {
		site_name: readTrimmed(form, 'site_name') || 'My Site',
		site_name_font: readOptionalString(form, 'site_name_font'),
		logo_path: readOptionalString(form, 'logo_path'),
		primary_font: readOptionalString(form, 'primary_font'),
		theme: parseSiteThemeForm(form),
		default_seo_title: readOptionalString(form, 'default_seo_title'),
		default_seo_description: readOptionalString(form, 'default_seo_description'),
	};
}
