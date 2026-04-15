import type { ResolvedSiteTheme } from './types'

type ThemeObject = Record<string, unknown>;

function isObject(value: unknown): value is ThemeObject {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export const DEFAULT_SITE_THEME: ResolvedSiteTheme = {
	fonts: {
		body: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
		heading: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
	},
	colors: {
		bg: '#ffffff',
		panel: 'rgb(251, 249, 249)',
		text: '#0f172a',
		textMuted: '#334155',
		border: '#838271',
		borderSoft: '#f0f1e3',
		buttonBg: '#e1ea875e',
		buttonBgHover: '#d4dfec35',
		buttonText: '#757646',
		buttonTextHover: '#5c5e62d3',
	},
	layout: {
		containerWidth: '72rem',
		contentWidth: '48rem',
	},
	radius: {
		card: '1rem',
		button: '0.5rem',
	},
};

export function resolveSiteTheme(
	input: unknown,
	primaryFont?: string | null,
	headingFont?: string | null,
): ResolvedSiteTheme {
	const theme = isObject(input) ? input : {};
	const colors = isObject(theme.colors) ? theme.colors : {};
	const layout = isObject(theme.layout) ? theme.layout : {};
	const radius = isObject(theme.radius) ? theme.radius : {};

	return {
		fonts: {
			body: primaryFont?.trim() || DEFAULT_SITE_THEME.fonts.body,
			heading: headingFont?.trim() || primaryFont?.trim() || DEFAULT_SITE_THEME.fonts.heading,
		},
		colors: {
			bg: typeof colors.bg === 'string' ? colors.bg : DEFAULT_SITE_THEME.colors.bg,
			panel: typeof colors.panel === 'string' ? colors.panel : DEFAULT_SITE_THEME.colors.panel,
			text: typeof colors.text === 'string' ? colors.text : DEFAULT_SITE_THEME.colors.text,
			textMuted:
				typeof colors.textMuted === 'string' ? colors.textMuted : DEFAULT_SITE_THEME.colors.textMuted,
			border: typeof colors.border === 'string' ? colors.border : DEFAULT_SITE_THEME.colors.border,
			borderSoft:
				typeof colors.borderSoft === 'string' ? colors.borderSoft : DEFAULT_SITE_THEME.colors.borderSoft,
			buttonBg:
				typeof colors.buttonBg === 'string' ? colors.buttonBg : DEFAULT_SITE_THEME.colors.buttonBg,
			buttonBgHover:
				typeof colors.buttonBgHover === 'string'
					? colors.buttonBgHover
					: DEFAULT_SITE_THEME.colors.buttonBgHover,
			buttonText:
				typeof colors.buttonText === 'string' ? colors.buttonText : DEFAULT_SITE_THEME.colors.buttonText,
			buttonTextHover:
				typeof colors.buttonTextHover === 'string'
					? colors.buttonTextHover
					: DEFAULT_SITE_THEME.colors.buttonTextHover,
		},
		layout: {
			containerWidth:
				typeof layout.containerWidth === 'string'
					? layout.containerWidth
					: DEFAULT_SITE_THEME.layout.containerWidth,
			contentWidth:
				typeof layout.contentWidth === 'string' ? layout.contentWidth : DEFAULT_SITE_THEME.layout.contentWidth,
		},
		radius: {
			card: typeof radius.card === 'string' ? radius.card : DEFAULT_SITE_THEME.radius.card,
			button: typeof radius.button === 'string' ? radius.button : DEFAULT_SITE_THEME.radius.button,
		},
	};
}

export function siteThemeStyleVars(theme: ResolvedSiteTheme): string {
	return [
		`--site-font-body: ${theme.fonts.body}`,
		`--site-font-heading: ${theme.fonts.heading}`,
		`--site-color-bg: ${theme.colors.bg}`,
		`--site-color-panel: ${theme.colors.panel}`,
		`--site-color-text: ${theme.colors.text}`,
		`--site-color-text-muted: ${theme.colors.textMuted}`,
		`--site-color-border: ${theme.colors.border}`,
		`--site-color-border-soft: ${theme.colors.borderSoft}`,
		`--site-color-button-bg: ${theme.colors.buttonBg}`,
		`--site-color-button-bg-hover: ${theme.colors.buttonBgHover}`,
		`--site-color-button-text: ${theme.colors.buttonText}`,
		`--site-color-button-text-hover: ${theme.colors.buttonTextHover}`,
		`--site-container-width: ${theme.layout.containerWidth}`,
		`--site-content-width: ${theme.layout.contentWidth}`,
		`--site-radius-card: ${theme.radius.card}`,
		`--site-radius-button: ${theme.radius.button}`,
	].join('; ');
}
