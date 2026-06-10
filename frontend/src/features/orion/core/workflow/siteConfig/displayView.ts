import { resolveSiteTheme } from '../../../../siteConfig/core/theme';
import type { ResolvedSiteTheme, SiteConfig, SiteTheme } from '../../../../siteConfig/core/types';
import { colorsFromThemeDraft } from './cards/theme/definition';
import type { OrionSiteProposal, OrionSiteSummary } from './types';

export type SiteConfigDisplay = {
	site: SiteConfig;
	resolvedTheme: ResolvedSiteTheme;
	themeMode: string;
};

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function baseSiteConfig(saved?: SiteConfig | null): SiteConfig {
	return saved ?? {
		id: 1,
		identity: {
			site_name: 'My Site',
			logo_path: null,
			logo_alt_text: null,
		},
		brand: {
			site_name_font: null,
		},
		theme: {},
		seo_defaults: {
			title: null,
			description: null,
		},
	};
}

function copyTheme(theme: SiteTheme | null | undefined): SiteTheme {
	return {
		...(theme ?? {}),
		colors: theme?.colors ? { ...theme.colors } : undefined,
		layout: theme?.layout ? { ...theme.layout } : undefined,
		radius: theme?.radius ? { ...theme.radius } : undefined,
	};
}

function currentSummaryCardKey(summary: OrionSiteSummary): string | null {
	return typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
}

function hasText(value: string): boolean {
	return Boolean(value.trim());
}

function hasAnyText(values: string[]): boolean {
	return values.some((value) => hasText(value));
}

function summaryThemeMode(summary: OrionSiteSummary): string {
	return summary.theme_mode.trim();
}

function themeModeFromProposal(proposal: OrionSiteProposal): string {
	const summary = proposal.metadata?.orion_summary;
	if (!isRecord(summary)) return '';
	return typeof summary.theme_mode === 'string' ? summary.theme_mode.trim() : '';
}

function mergedThemeFromProposal(proposal: OrionSiteProposal, base: SiteConfig): SiteTheme {
	const theme = copyTheme(base.theme);
	const proposalTheme =
		proposal.theme && typeof proposal.theme === 'object' && !Array.isArray(proposal.theme)
			? proposal.theme
			: {};
	const colors =
		proposalTheme.colors && typeof proposalTheme.colors === 'object' && !Array.isArray(proposalTheme.colors)
			? proposalTheme.colors
			: null;
	const layout =
		proposalTheme.layout && typeof proposalTheme.layout === 'object' && !Array.isArray(proposalTheme.layout)
			? proposalTheme.layout
			: null;
	const radius =
		proposalTheme.radius && typeof proposalTheme.radius === 'object' && !Array.isArray(proposalTheme.radius)
			? proposalTheme.radius
			: null;

	return {
		...theme,
		...proposalTheme,
		primary_font: proposal.primary_font ?? theme.primary_font ?? null,
		colors: colors ? { ...(theme.colors ?? {}), ...colors } : theme.colors,
		layout: layout ? { ...(theme.layout ?? {}), ...layout } : theme.layout,
		radius: radius ? { ...(theme.radius ?? {}), ...radius } : theme.radius,
	};
}

function mergedThemeFromSummary(summary: OrionSiteSummary, base: SiteConfig): SiteTheme {
	const cardKey = currentSummaryCardKey(summary);
	const theme = copyTheme(base.theme);

	if (cardKey === 'typography' || hasText(summary.primary_font)) {
		theme.primary_font = summary.primary_font.trim() || null;
	}

	if (
		cardKey === 'theme' ||
		hasAnyText([summary.primary_color, summary.accent_color, summary.theme_mode])
	) {
		theme.colors = colorsFromThemeDraft({
			primary_color: summary.primary_color,
			accent_color: summary.accent_color,
			theme_mode: summary.theme_mode === 'dark' ? 'dark' : summary.theme_mode === 'light' ? 'light' : '',
		});
	}

	if (
		cardKey === 'components' ||
		hasAnyText([
			summary.container_width,
			summary.content_width,
			summary.card_radius,
			summary.button_radius,
			summary.input_radius,
		])
	) {
		theme.layout = {
			container_width: summary.container_width.trim() || null,
			content_width: summary.content_width.trim() || null,
		};
		theme.radius = {
			card: summary.card_radius.trim() || null,
			button: summary.button_radius.trim() || null,
			input: summary.input_radius.trim() || null,
		};
	}

	return theme;
}

export function siteConfigDisplayFromProposal(
	proposal: OrionSiteProposal,
	saved?: SiteConfig | null,
): SiteConfigDisplay {
	const base = baseSiteConfig(saved);
	const site: SiteConfig = {
		...base,
		identity: {
			...base.identity,
			site_name: proposal.site_name || base.identity.site_name,
			logo_path: proposal.logo_path ?? base.identity.logo_path,
		},
		brand: {
			...base.brand,
			site_name_font: proposal.site_name_font ?? base.brand.site_name_font,
		},
		theme: mergedThemeFromProposal(proposal, base),
		seo_defaults: {
			...base.seo_defaults,
			title: proposal.default_seo_title ?? base.seo_defaults.title,
			description: proposal.default_seo_description ?? base.seo_defaults.description,
		},
	};

	return {
		site,
		resolvedTheme: resolveSiteTheme(site.theme, site.theme.primary_font),
		themeMode: themeModeFromProposal(proposal),
	};
}

export function siteConfigDisplayFromSummary(
	summary: OrionSiteSummary,
	saved: SiteConfig,
): SiteConfigDisplay {
	const base = baseSiteConfig(saved);
	const cardKey = currentSummaryCardKey(summary);
	const site: SiteConfig = {
		...base,
		identity: {
			...base.identity,
			site_name:
				cardKey === 'branding'
					? summary.site_name.trim()
					: summary.site_name.trim() || base.identity.site_name,
			logo_path:
				cardKey === 'branding' || hasText(summary.logo_path)
					? summary.logo_path.trim() || null
					: base.identity.logo_path,
		},
		brand: {
			...base.brand,
			site_name_font:
				cardKey === 'branding' || hasText(summary.site_name_font)
					? summary.site_name_font.trim() || null
					: base.brand.site_name_font,
		},
		theme: mergedThemeFromSummary(summary, base),
		seo_defaults: {
			...base.seo_defaults,
			title:
				cardKey === 'seo' || hasText(summary.seo_title)
					? summary.seo_title.trim() || null
					: base.seo_defaults.title,
			description:
				cardKey === 'seo' || hasText(summary.seo_description)
					? summary.seo_description.trim() || null
					: base.seo_defaults.description,
		},
	};

	return {
		site,
		resolvedTheme: resolveSiteTheme(site.theme, site.theme.primary_font),
		themeMode: summaryThemeMode(summary),
	};
}
