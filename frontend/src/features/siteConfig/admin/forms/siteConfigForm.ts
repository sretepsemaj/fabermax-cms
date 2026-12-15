import { parseIdentitySettings } from '../../core/identitySettings';
import { normalizeHexColor } from '../../../../lib/cssColor';
import { PALETTE_KEYS } from '../../core/palette';
import type { PaletteSource, SiteConfigReplacePayload, SiteTheme, SiteThemeColors, SiteThemeFonts, SiteThemePalette, SiteThemeScale } from '../../core/types';
import type { ThemeContrast, ThemeMotion, ThemePictures, ThemeSpacing, ThemeTextSize } from '../../../../components/tokens/scale';
import {
	KEEP_SAVED_FONT,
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

function parseThemeColors(colorValues: Partial<Record<SiteThemeColorKey, string>> | null): SiteThemeColors | null {
	if (!colorValues) return null;

	return {
		page:
			colorValues.page_bg || colorValues.page_panel || colorValues.page_text || colorValues.page_text_muted || colorValues.page_border
				? {
					bg: colorValues.page_bg,
					panel: colorValues.page_panel,
					text: colorValues.page_text,
					text_muted: colorValues.page_text_muted,
					border: colorValues.page_border,
				}
				: null,
		header:
			colorValues.header_bg || colorValues.header_text || colorValues.header_border || colorValues.header_accent
				? {
					bg: colorValues.header_bg,
					text: colorValues.header_text,
					border: colorValues.header_border,
					accent: colorValues.header_accent,
				}
				: null,
			footer:
			colorValues.footer_bg || colorValues.footer_text || colorValues.footer_border
				? {
					bg: colorValues.footer_bg,
					text: colorValues.footer_text,
					border: colorValues.footer_border,
				}
				: null,
		button:
			colorValues.button_bg || colorValues.button_bg_hover || colorValues.button_text || colorValues.button_text_hover
				? {
					bg: colorValues.button_bg,
					bg_hover: colorValues.button_bg_hover,
					text: colorValues.button_text,
					text_hover: colorValues.button_text_hover,
				}
				: null,
	};
}

// The palette card's seven circles, sent with every save so a stored palette is never
// dropped. The backend checks it and sets the page and button colors from it.
function parsePalette(form: FormData): SiteThemePalette | null {
	const colors = Object.fromEntries(PALETTE_KEYS.map((key) => [key, normalizeHexColor(readTrimmed(form, `palette_${key}`))]));
	if (PALETTE_KEYS.some((key) => !colors[key])) return null;
	const source = readTrimmed(form, 'palette_source');
	const known: PaletteSource[] = ['human', 'ready', 'orion', 'old_site'];
	const paletteSource = known.includes(source as PaletteSource) ? (source as PaletteSource) : 'human';
	return {
		...colors,
		source: paletteSource,
		ready_key: paletteSource === 'ready' ? readOptionalString(form, 'palette_ready_key') : null,
	};
}

function parseThemeFonts(form: FormData): SiteThemeFonts | null {
	const font = (role: string) => {
		const value = readOptionalString(form, `${role}_font`);
		return value === KEEP_SAVED_FONT ? readOptionalString(form, `saved_${role}_font`) : value;
	};
	const primary = font('primary') || 'system-sans';
	const brand = font('brand');
	const nav = font('nav');
	if (!primary && !brand && !nav) return null;
	return {
		primary,
		brand,
		nav,
		...(form.has('heading_font') ? { heading: font('heading') } : {}),
	};
}

function parseSiteThemeForm(form: FormData): SiteTheme {
	const fonts = parseThemeFonts(form);
	const palette = parsePalette(form);
	const groups = parseThemeColors(
		readThemeGroup<SiteThemeColorKey>(form, 'theme_colors', SITE_THEME_COLOR_KEYS, normalizeHexColor),
	);
	const colors = groups || palette ? { ...(groups ?? {}), palette } : null;
	return {
		preset_key: readOptionalString(form, 'theme_preset_key'),
		fonts,
		colors,
		layout: readThemeGroup<SiteThemeLayoutKey>(form, 'theme_layout', SITE_THEME_LAYOUT_KEYS),
		radius: readThemeGroup<SiteThemeRadiusKey>(form, 'theme_radius', SITE_THEME_RADIUS_KEYS),
		scale: parseThemeScale(form),
	};
}

// Only the scale fields the form sent; the backend checks each is one of its choices.
function parseThemeScale(form: FormData): SiteThemeScale | null {
	const scale: SiteThemeScale = {};
	const textSize = readOptionalString(form, 'scale_text_size');
	const contrast = readOptionalString(form, 'scale_contrast');
	const spacing = readOptionalString(form, 'scale_spacing');
	const motion = readOptionalString(form, 'scale_motion');
	if (textSize) scale.text_size = textSize as ThemeTextSize;
	if (contrast) scale.contrast = contrast as ThemeContrast;
	if (spacing) scale.spacing = spacing as ThemeSpacing;
	if (motion) scale.motion = motion as ThemeMotion;
	const pictures = readOptionalString(form, 'scale_pictures');
	if (pictures) scale.pictures = pictures as ThemePictures;
	return Object.keys(scale).length > 0 ? scale : null;
}

export function parseSiteConfigForm(form: FormData): SiteConfigReplacePayload {
	const siteName = readTrimmed(form, 'site_name') || 'My Site';

	return {
		identity: {
			...parseIdentitySettings(form),
			site_name: siteName,
			logo_media_key: readOptionalString(form, 'logo_media_key'),
			logo_alt_text: readOptionalString(form, 'logo_alt_text') || siteName,
		},
		theme: parseSiteThemeForm(form),
		seo_defaults: {
			title: readOptionalString(form, 'default_seo_title'),
			description: readOptionalString(form, 'default_seo_description'),
		},
	};
}
