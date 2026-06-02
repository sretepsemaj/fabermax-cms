import type { OrionSiteSummary } from '../../../../../core/workflow/siteConfig';
import type { OrionsiteConfigBrandingDraft } from '../../../../../core/workflow/siteConfig/cards/branding';
import type { SiteConfig } from '../../../../../../siteConfig/core/types';
import {
	SITE_SETTINGS_BRANDING_CARD_KEY,
	SITE_SETTINGS_TYPOGRAPHY_CARD_KEY,
	type siteConfigCard,
} from '../types';

export function brandingDraftFromSiteSummary(summary: OrionSiteSummary | null): OrionsiteConfigBrandingDraft | null {
	if (!summary) return null;
	const cardSummary = brandingDraftFromModelInput(summary.model_input);
	if (cardSummary) return cardSummary;

	return {
		site_name: summary.site_name || '',
		logo_path: null,
		site_name_font: null,
	};
}

export function savedBrandingValuesFromSiteSummary(
	summary: OrionSiteSummary | null,
): OrionsiteConfigBrandingDraft | null {
	return brandingDraftFromSiteSummary(summary);
}

export function isBrandingSummary(summary: OrionSiteSummary | null): summary is OrionSiteSummary {
	return Boolean(summary?.model_input && summary.model_input.card_key === SITE_SETTINGS_BRANDING_CARD_KEY);
}

export function brandingPatchFromSiteSummary(summary: OrionSiteSummary): Partial<SiteConfig> {
	const draft = brandingDraftFromSiteSummary(summary);
	if (!draft) return {};

	return {
		identity: {
			site_name: draft.site_name,
			logo_path: draft.logo_path || null,
			logo_alt_text: draft.site_name || null,
		},
		brand: {
			site_name_font: draft.site_name_font || null,
		},
	};
}

export const brandingCard: siteConfigCard = {
	cardKey: SITE_SETTINGS_BRANDING_CARD_KEY,
	title: 'Branding',
	saveLabel: 'Save branding',
	entryMessage: 'You’re on Branding. This card controls the site name, optional logo path, and optional site-name font.',
	successMessage: 'Branding saved. Next, let’s choose the main typography for the site.',
	nextCardKey: SITE_SETTINGS_TYPOGRAPHY_CARD_KEY,
	draftFromSummary: brandingDraftFromSiteSummary,
	isSummary: isBrandingSummary,
	patchFromSummary: brandingPatchFromSiteSummary,
};

function brandingDraftFromModelInput(value: unknown): OrionsiteConfigBrandingDraft | null {
	if (!isRecord(value)) return null;
	const cardSummary = value.card_summary;
	if (!isRecord(cardSummary)) return null;

	return {
		site_name: stringValue(cardSummary.site_name),
		logo_path: stringValue(cardSummary.logo_path) || null,
		site_name_font: stringValue(cardSummary.site_name_font) || null,
	};
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}
