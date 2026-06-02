import type { OrionSiteSummary } from '../../../../core/workflow/siteConfig';
import type { SiteConfig } from '../../../../../siteConfig/core/types';

export const SITE_SETTINGS_BRANDING_CARD_KEY = 'branding';
export const SITE_SETTINGS_TYPOGRAPHY_CARD_KEY = 'typography';
export const SITE_SETTINGS_THEME_CARD_KEY = 'theme';

export type siteConfigCard = {
	cardKey: string;
	title: string;
	saveLabel: string;
	entryMessage: string;
	successMessage: string;
	nextCardKey: string | null;
	draftFromSummary: (summary: OrionSiteSummary | null) => Record<string, unknown> | null;
	isSummary: (summary: OrionSiteSummary | null) => summary is OrionSiteSummary;
	patchFromSummary: (summary: OrionSiteSummary) => Partial<SiteConfig>;
};
