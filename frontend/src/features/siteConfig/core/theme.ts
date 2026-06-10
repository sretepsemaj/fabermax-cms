import type { ResolvedSiteTheme } from './types';

type ThemeObject = Record<string, unknown>;

function isObject(value: unknown): value is ThemeObject {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export const DEFAULT_SITE_THEME: ResolvedSiteTheme = {
	fonts: {
		body: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
		header: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
	},
	colors: {
		bg: '#ffffff',
		panel: '#fbf9f9',
		text: '#0f172a',
		text_muted: '#334155',
		border: '#838271',
		border_soft: '#f0f1e3',
		button_bg: '#e1ea87',
		button_bg_hover: '#d4dfec',
		button_text: '#757646',
		button_text_hover: '#5c5e62',
	},
	layout: {
		container_width: '72rem',
		content_width: '48rem',
	},
	radius: {
		card: '1rem',
		button: '0.5rem',
		input: '6px',
	},
};

export function resolveSiteTheme(
	input: unknown,
	primaryFont?: string | null,
): ResolvedSiteTheme {
	const theme = isObject(input) ? input : {};
	const colors = isObject(theme.colors) ? theme.colors : {};
	const layout = isObject(theme.layout) ? theme.layout : {};
	const radius = isObject(theme.radius) ? theme.radius : {};

	return {
		fonts: {
			body: primaryFont?.trim() || DEFAULT_SITE_THEME.fonts.body,
			header: primaryFont?.trim() || DEFAULT_SITE_THEME.fonts.header,
		},
		colors: {
			bg: typeof colors.bg === 'string' ? colors.bg : DEFAULT_SITE_THEME.colors.bg,
			panel: typeof colors.panel === 'string' ? colors.panel : DEFAULT_SITE_THEME.colors.panel,
			text: typeof colors.text === 'string' ? colors.text : DEFAULT_SITE_THEME.colors.text,
			text_muted:
				typeof colors.text_muted === 'string'
					? colors.text_muted
					: DEFAULT_SITE_THEME.colors.text_muted,
			border: typeof colors.border === 'string' ? colors.border : DEFAULT_SITE_THEME.colors.border,
			border_soft:
				typeof colors.border_soft === 'string'
					? colors.border_soft
					: DEFAULT_SITE_THEME.colors.border_soft,
			button_bg:
				typeof colors.button_bg === 'string'
					? colors.button_bg
					: DEFAULT_SITE_THEME.colors.button_bg,
			button_bg_hover:
				typeof colors.button_bg_hover === 'string'
					? colors.button_bg_hover
					: DEFAULT_SITE_THEME.colors.button_bg_hover,
			button_text:
				typeof colors.button_text === 'string'
					? colors.button_text
					: DEFAULT_SITE_THEME.colors.button_text,
			button_text_hover:
				typeof colors.button_text_hover === 'string'
					? colors.button_text_hover
					: DEFAULT_SITE_THEME.colors.button_text_hover,
		},
		layout: {
			container_width:
				typeof layout.container_width === 'string'
					? layout.container_width
					: DEFAULT_SITE_THEME.layout.container_width,
			content_width:
				typeof layout.content_width === 'string'
					? layout.content_width
					: DEFAULT_SITE_THEME.layout.content_width,
		},
		radius: {
			card: typeof radius.card === 'string' ? radius.card : DEFAULT_SITE_THEME.radius.card,
			button: typeof radius.button === 'string' ? radius.button : DEFAULT_SITE_THEME.radius.button,
			input: typeof radius.input === 'string' ? radius.input : DEFAULT_SITE_THEME.radius.input,
		},
	};
}

export function siteThemeStyleVars(
	theme: ResolvedSiteTheme,
	siteNameFont?: string | null,
): string {
	return [
		`--site-font-body: ${theme.fonts.body}`,
		`--site-font-heading: ${theme.fonts.header}`,
		`--site-font-siteName: ${siteNameFont?.trim() || theme.fonts.header}`,
		`--site-color-bg: ${theme.colors.bg}`,
		`--site-color-panel: ${theme.colors.panel}`,
		`--site-color-text: ${theme.colors.text}`,
		`--site-color-text-muted: ${theme.colors.text_muted}`,
		`--site-color-border: ${theme.colors.border}`,
		`--site-color-border-soft: ${theme.colors.border_soft}`,
		`--site-color-button-bg: ${theme.colors.button_bg}`,
		`--site-color-button-bg-hover: ${theme.colors.button_bg_hover}`,
		`--site-color-button-text: ${theme.colors.button_text}`,
		`--site-color-button-text-hover: ${theme.colors.button_text_hover}`,
		`--site-container-width: ${theme.layout.container_width}`,
		`--site-content-width: ${theme.layout.content_width}`,
		`--site-radius-card: ${theme.radius.card}`,
		`--site-radius-button: ${theme.radius.button}`,
		`--site-radius-input: ${theme.radius.input}`,
	].join('; ');
}
