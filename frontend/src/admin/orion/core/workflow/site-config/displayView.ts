// What the site settings page shows while Orion has a draft: the site and
// its resolved theme, from a proposal or a summary.
import { resolveSiteTheme } from '../../../../site-settings/core/theme';
import type { ResolvedSiteTheme, SiteConfig } from '../../../../site-settings/core/types';
import type { OrionSiteProposal, OrionSiteSummary } from './types';
import {
	currentSummaryCardKey,
	hasText,
	mergedThemeFromProposal,
	mergedThemeFromSummary,
	summaryThemeMode,
	themeModeFromProposal,
} from './displayTheme';

export type SiteConfigDisplay = {
	site: SiteConfig;
	resolvedTheme: ResolvedSiteTheme;
	themeMode: string;
};

function baseSiteConfig(saved?: SiteConfig | null): SiteConfig {
	return saved ?? {
		id: 1,
		identity: {
			site_name: 'My Site',
			logo_path: null,
			logo_alt_text: null,
		},
		theme: {},
		seo_defaults: {
			title: null,
			description: null,
		},
	};
}

export function siteConfigDisplayFromProposal(
	proposal: OrionSiteProposal,
	saved?: SiteConfig | null,
): SiteConfigDisplay {
	const base = baseSiteConfig(saved);
	const theme = mergedThemeFromProposal(proposal, base);
	const site: SiteConfig = {
		...base,
		identity: {
			...base.identity,
			site_name: proposal.site_name || base.identity.site_name,
			logo_path: proposal.logo_path ?? base.identity.logo_path,
			logo_alt_text: proposal.logo_alt_text ?? base.identity.logo_alt_text,
		},
		theme,
		seo_defaults: {
			...base.seo_defaults,
			title: proposal.default_seo_title ?? base.seo_defaults.title,
			description: proposal.default_seo_description ?? base.seo_defaults.description,
		},
	};

	return {
		site,
		resolvedTheme: resolveSiteTheme(site.theme),
		themeMode: themeModeFromProposal(proposal),
	};
}

export function siteConfigDisplayFromSummary(
	summary: OrionSiteSummary,
	saved: SiteConfig,
): SiteConfigDisplay {
	const base = baseSiteConfig(saved);
	const cardKey = currentSummaryCardKey(summary);
	const theme = mergedThemeFromSummary(summary, base);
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
			logo_alt_text:
				cardKey === 'branding' || hasText(summary.logo_alt_text)
					? summary.logo_alt_text.trim() || null
					: base.identity.logo_alt_text,
		},
		theme,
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
		resolvedTheme: resolveSiteTheme(site.theme),
		themeMode: summaryThemeMode(summary),
	};
}
