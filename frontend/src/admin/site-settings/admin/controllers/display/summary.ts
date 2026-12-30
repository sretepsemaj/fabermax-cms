// The site settings summary: an empty one, one read from saved settings,
// and checks for summaries and Orion proposals.
import type { OrionSiteProposal } from '../../../../orion/core/workflow/site-config';
import { resolveSiteTheme } from '../../../core/theme';
import type { SiteConfig } from '../../../core/types';
import type { SiteConfigSummary } from './types';

export function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export function isSiteConfigSummary(value: unknown): value is SiteConfigSummary {
	return isRecord(value) && typeof value.site_name === 'string' && Array.isArray(value.missing_fields);
}

export function emptySiteConfigSummary(): SiteConfigSummary {
	return {
		site_name: 'My Site',
		short_description: '',
		logo_preference: '',
		logo_path: '',
		logo_alt_text: '',
		site_name_font: '',
		brand_font: '',
		style_words: [],
		color_preferences: [],
		font_preference: '',
		primary_font: '',
		nav_font: '',
		primary_color: '',
		accent_color: '',
		theme_mode: '',
		page_bg: '',
		page_panel: '',
		page_text: '',
		page_text_muted: '',
		page_border: '',
		header_bg: '',
		header_text: '',
		header_border: '',
		footer_bg: '',
		footer_text: '',
		footer_border: '',
		button_bg: '',
		button_bg_hover: '',
		button_text: '',
		button_text_hover: '',
		corner_style: 'soft',
		container_width: '',
		content_width: '',
		card_radius: '',
		button_radius: '',
		input_radius: '',
		seo_title: '',
		seo_description: '',
		missing_fields: [],
	};
}

export function committedSiteConfigSummary(
	summary: unknown,
): SiteConfigSummary {
	return isSiteConfigSummary(summary) ? summary : emptySiteConfigSummary();
}

export function siteConfigSummaryFromSite(site: SiteConfig): SiteConfigSummary {
	const identity: Partial<SiteConfig['identity']> = isRecord(site.identity) ? site.identity : {};
	const theme = isRecord(site.theme) ? site.theme : {};
	const themeFonts = isRecord(theme.fonts) ? theme.fonts : {};
	const seoDefaults = isRecord(site.seo_defaults) ? site.seo_defaults : {};
	const resolvedTheme = resolveSiteTheme(theme);
	return {
		...emptySiteConfigSummary(),
		site_name: typeof identity.site_name === 'string' && identity.site_name.trim() ? identity.site_name : 'My Site',
		logo_path: typeof identity.logo_path === 'string' ? identity.logo_path.trim() : '',
		logo_alt_text: typeof identity.logo_alt_text === 'string' ? identity.logo_alt_text.trim() : '',
		site_name_font: typeof themeFonts.brand === 'string' ? themeFonts.brand.trim() : '',
		brand_font: typeof themeFonts.brand === 'string' ? themeFonts.brand.trim() : '',
		font_preference: typeof themeFonts.primary === 'string' ? themeFonts.primary.trim() : '',
		primary_font: typeof themeFonts.primary === 'string' ? themeFonts.primary.trim() : '',
		nav_font: typeof themeFonts.nav === 'string' ? themeFonts.nav.trim() : '',
		page_bg: resolvedTheme.colors.page.bg,
		page_panel: resolvedTheme.colors.page.panel,
		page_text: resolvedTheme.colors.page.text,
		page_text_muted: resolvedTheme.colors.page.text_muted,
		page_border: resolvedTheme.colors.page.border,
		header_bg: resolvedTheme.colors.header.bg,
		header_text: resolvedTheme.colors.header.text,
		header_border: resolvedTheme.colors.header.border,
		footer_bg: resolvedTheme.colors.footer.bg,
		footer_text: resolvedTheme.colors.footer.text,
		footer_border: resolvedTheme.colors.footer.border,
		button_bg: resolvedTheme.colors.button.bg,
		button_bg_hover: resolvedTheme.colors.button.bg_hover,
		button_text: resolvedTheme.colors.button.text,
		button_text_hover: resolvedTheme.colors.button.text_hover,
		container_width: resolvedTheme.layout.container_width,
		content_width: resolvedTheme.layout.content_width,
		card_radius: resolvedTheme.radius.card,
		button_radius: resolvedTheme.radius.button,
		input_radius: resolvedTheme.radius.input,
		seo_title: typeof seoDefaults.title === 'string' ? seoDefaults.title.trim() : '',
		seo_description: typeof seoDefaults.description === 'string' ? seoDefaults.description.trim() : '',
	};
}

export function isSiteConfigProposal(value: unknown): value is OrionSiteProposal {
	return isRecord(value) && typeof value.site_name === 'string' && 'metadata' in value;
}
