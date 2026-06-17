import type { ResolvedSiteTheme } from '../types';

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
