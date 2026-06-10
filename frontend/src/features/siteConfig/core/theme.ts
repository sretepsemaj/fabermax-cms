import type {
	ResolvedSiteTheme,
	SiteTheme,
	SiteThemeButtonColors,
	SiteThemeFooterColors,
	SiteThemeHeaderColors,
	SiteThemePageColors,
} from './types';

type ThemeObject = Record<string, unknown>;

function isObject(value: unknown): value is ThemeObject {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function asString(value: unknown): string | null {
	return typeof value === 'string' && value.trim() ? value : null;
}

export const DEFAULT_SITE_THEME: ResolvedSiteTheme = {
	fonts: {
		primary: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
		brand: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
		nav: 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
	},
	colors: {
		page: {
			bg: '#ffffff',
			panel: '#fbf9f9',
			text: '#0f172a',
			text_muted: '#334155',
			border: '#838271',
		},
		header: {
			bg: '#ffffff',
			text: '#0f172a',
			border: '#f0f1e3',
		},
		footer: {
			bg: '#f0f1e3',
			text: '#334155',
			border: '#d8dbc7',
		},
		button: {
			bg: '#e1ea87',
			bg_hover: '#d4dfec',
			text: '#757646',
			text_hover: '#5c5e62',
		},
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

function resolvePageColors(colors: ThemeObject): Required<Record<keyof SiteThemePageColors, string>> {
	const page = isObject(colors.page) ? colors.page : {};
	return {
		bg: asString(page.bg) ?? asString(colors.bg) ?? DEFAULT_SITE_THEME.colors.page.bg,
		panel: asString(page.panel) ?? asString(colors.panel) ?? DEFAULT_SITE_THEME.colors.page.panel,
		text: asString(page.text) ?? asString(colors.text) ?? DEFAULT_SITE_THEME.colors.page.text,
		text_muted:
			asString(page.text_muted) ?? asString(colors.text_muted) ?? DEFAULT_SITE_THEME.colors.page.text_muted,
		border: asString(page.border) ?? asString(colors.border) ?? DEFAULT_SITE_THEME.colors.page.border,
	};
}

function resolveHeaderColors(colors: ThemeObject, page: Required<Record<keyof SiteThemePageColors, string>>): Required<Record<keyof SiteThemeHeaderColors, string>> {
	const header = isObject(colors.header) ? colors.header : {};
	return {
		bg: asString(header.bg) ?? page.panel,
		text: asString(header.text) ?? page.text,
		border: asString(header.border) ?? asString(colors.border_soft) ?? page.border,
	};
}

function resolveFooterColors(colors: ThemeObject, page: Required<Record<keyof SiteThemePageColors, string>>): Required<Record<keyof SiteThemeFooterColors, string>> {
	const footer = isObject(colors.footer) ? colors.footer : {};
	return {
		bg: asString(footer.bg) ?? DEFAULT_SITE_THEME.colors.footer.bg,
		text: asString(footer.text) ?? page.text,
		border: asString(footer.border) ?? asString(colors.border_soft) ?? page.border,
	};
}

function resolveButtonColors(colors: ThemeObject): Required<Record<keyof SiteThemeButtonColors, string>> {
	const button = isObject(colors.button) ? buttonLike(colors.button) : {};
	return {
		bg: asString(button.bg) ?? asString(colors.button_bg) ?? DEFAULT_SITE_THEME.colors.button.bg,
		bg_hover:
			asString(button.bg_hover) ??
			asString(colors.button_bg_hover) ??
			DEFAULT_SITE_THEME.colors.button.bg_hover,
		text: asString(button.text) ?? asString(colors.button_text) ?? DEFAULT_SITE_THEME.colors.button.text,
		text_hover:
			asString(button.text_hover) ??
			asString(colors.button_text_hover) ??
			DEFAULT_SITE_THEME.colors.button.text_hover,
	};
}

function buttonLike(value: ThemeObject): ThemeObject {
	return value;
}

export function resolveSiteTheme(input: unknown): ResolvedSiteTheme {
	const theme = isObject(input) ? input : {};
	const themeFonts = isObject(theme.fonts) ? theme.fonts : {};
	const colors = isObject(theme.colors) ? theme.colors : {};
	const layout = isObject(theme.layout) ? theme.layout : {};
	const radius = isObject(theme.radius) ? theme.radius : {};
	const primaryFont = asString(themeFonts.primary) ?? asString(theme.primary_font) ?? DEFAULT_SITE_THEME.fonts.primary;
	const brandFont = asString(themeFonts.brand) ?? primaryFont;
	const navFont = asString(themeFonts.nav) ?? primaryFont;
	const page = resolvePageColors(colors);
	const header = resolveHeaderColors(colors, page);
	const footer = resolveFooterColors(colors, page);
	const button = resolveButtonColors(colors);

	return {
		fonts: {
			primary: primaryFont,
			brand: brandFont,
			nav: navFont,
		},
		colors: {
			page,
			header,
			footer,
			button,
		},
		layout: {
			container_width:
				asString(layout.container_width) ?? DEFAULT_SITE_THEME.layout.container_width,
			content_width:
				asString(layout.content_width) ?? DEFAULT_SITE_THEME.layout.content_width,
		},
		radius: {
			card: asString(radius.card) ?? DEFAULT_SITE_THEME.radius.card,
			button: asString(radius.button) ?? DEFAULT_SITE_THEME.radius.button,
			input: asString(radius.input) ?? DEFAULT_SITE_THEME.radius.input,
		},
	};
}

export function siteThemeStyleVars(theme: ResolvedSiteTheme): string {
	const pageBorderSoft = theme.colors.header.border || theme.colors.footer.border || theme.colors.page.border;
	return [
		`--site-font-body: ${theme.fonts.primary}`,
		`--site-font-heading: ${theme.fonts.primary}`,
		`--site-font-siteName: ${theme.fonts.brand}`,
		`--site-font-nav: ${theme.fonts.nav}`,
		`--site-color-bg: ${theme.colors.page.bg}`,
		`--site-color-panel: ${theme.colors.page.panel}`,
		`--site-color-text: ${theme.colors.page.text}`,
		`--site-color-text-muted: ${theme.colors.page.text_muted}`,
		`--site-color-border: ${theme.colors.page.border}`,
		`--site-color-border-soft: ${pageBorderSoft}`,
		`--site-color-header-bg: ${theme.colors.header.bg}`,
		`--site-color-header-text: ${theme.colors.header.text}`,
		`--site-color-header-border: ${theme.colors.header.border}`,
		`--site-color-footer-bg: ${theme.colors.footer.bg}`,
		`--site-color-footer-text: ${theme.colors.footer.text}`,
		`--site-color-footer-border: ${theme.colors.footer.border}`,
		`--site-color-button-bg: ${theme.colors.button.bg}`,
		`--site-color-button-bg-hover: ${theme.colors.button.bg_hover}`,
		`--site-color-button-text: ${theme.colors.button.text}`,
		`--site-color-button-text-hover: ${theme.colors.button.text_hover}`,
		`--site-container-width: ${theme.layout.container_width}`,
		`--site-content-width: ${theme.layout.content_width}`,
		`--site-radius-card: ${theme.radius.card}`,
		`--site-radius-button: ${theme.radius.button}`,
		`--site-radius-input: ${theme.radius.input}`,
	].join('; ');
}
