import type { ResolvedSiteTheme, SiteThemeColors, SiteThemeLayout, SiteThemeRadius } from '../../core/types';

export type SiteThemeColorKey = keyof SiteThemeColors;
export type SiteThemeLayoutKey = keyof SiteThemeLayout;
export type SiteThemeRadiusKey = keyof SiteThemeRadius;

type ThemeField<Key extends string> = {
	key: Key;
	label: string;
	name: string;
	id: string;
	value: string;
};

const COLOR_LABELS: Array<{ key: SiteThemeColorKey; label: string }> = [
	{ key: 'bg', label: 'Page background' },
	{ key: 'panel', label: 'Panel background' },
	{ key: 'text', label: 'Text' },
	{ key: 'text_muted', label: 'Muted text' },
	{ key: 'border', label: 'Border' },
	{ key: 'border_soft', label: 'Soft border' },
	{ key: 'button_bg', label: 'Button background' },
	{ key: 'button_bg_hover', label: 'Button hover background' },
	{ key: 'button_text', label: 'Button text' },
	{ key: 'button_text_hover', label: 'Button hover text' },
];

const LAYOUT_LABELS: Array<{ key: SiteThemeLayoutKey; label: string }> = [
	{ key: 'container_width', label: 'Container width' },
	{ key: 'content_width', label: 'Content width' },
];

const RADIUS_LABELS: Array<{ key: SiteThemeRadiusKey; label: string }> = [
	{ key: 'card', label: 'Card radius' },
	{ key: 'button', label: 'Button radius' },
	{ key: 'input', label: 'Input field radius' },
];

export function getSiteThemeColorFields(theme: ResolvedSiteTheme): Array<ThemeField<SiteThemeColorKey>> {
	return COLOR_LABELS.map((field) => ({
		...field,
		name: `theme_colors_${field.key}`,
		id: `theme_colors_${field.key}`,
		value: theme.colors[field.key],
	}));
}

export function getSiteThemeLayoutFields(theme: ResolvedSiteTheme): Array<ThemeField<SiteThemeLayoutKey>> {
	return LAYOUT_LABELS.map((field) => ({
		...field,
		name: `theme_layout_${field.key}`,
		id: `theme_layout_${field.key}`,
		value: theme.layout[field.key],
	}));
}

export function getSiteThemeRadiusFields(theme: ResolvedSiteTheme): Array<ThemeField<SiteThemeRadiusKey>> {
	return RADIUS_LABELS.map((field) => ({
		...field,
		name: `theme_radius_${field.key}`,
		id: `theme_radius_${field.key}`,
		value: theme.radius[field.key],
	}));
}

export const SITE_THEME_COLOR_KEYS = COLOR_LABELS.map((field) => field.key);
export const SITE_THEME_LAYOUT_KEYS = LAYOUT_LABELS.map((field) => field.key);
export const SITE_THEME_RADIUS_KEYS = RADIUS_LABELS.map((field) => field.key);
