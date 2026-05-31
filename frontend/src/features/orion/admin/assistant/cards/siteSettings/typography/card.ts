import type { OrionSiteSummary } from '../../../../../core/workflow/siteSettings';
import type { OrionSiteSettingsTypographyDraft } from '../../../../../core/workflow/siteSettings/cards/typography';
import type { SiteSettings } from '../../../../../../site/core/types';
import {
	SITE_SETTINGS_TYPOGRAPHY_CARD_KEY,
	type SiteSettingsCard,
} from '../types';

export function typographyDraftFromSiteSummary(
	summary: OrionSiteSummary | null,
): OrionSiteSettingsTypographyDraft | null {
	if (!summary) return null;
	const cardSummary = typographyDraftFromModelInput(summary.model_input);
	if (cardSummary) return cardSummary;

	return {
		primary_font: summary.font_preference || '',
	};
}

export function isTypographySummary(summary: OrionSiteSummary | null): summary is OrionSiteSummary {
	return Boolean(summary?.model_input && summary.model_input.card_key === SITE_SETTINGS_TYPOGRAPHY_CARD_KEY);
}

export function typographyPatchFromSiteSummary(summary: OrionSiteSummary): Partial<SiteSettings> {
	const draft = typographyDraftFromSiteSummary(summary);
	if (!draft) return {};

	return {
		primary_font: draft.primary_font || null,
	};
}

export const typographyCard: SiteSettingsCard = {
	cardKey: SITE_SETTINGS_TYPOGRAPHY_CARD_KEY,
	saveLabel: 'Save typography',
	successMessage: 'Typography saved. Next, let’s choose the site colors.',
	nextCardKey: 'theme_colors',
	draftFromSummary: typographyDraftFromSiteSummary,
	isSummary: isTypographySummary,
	patchFromSummary: typographyPatchFromSiteSummary,
};

function typographyDraftFromModelInput(value: unknown): OrionSiteSettingsTypographyDraft | null {
	if (!isRecord(value)) return null;
	const cardSummary = value.card_summary;
	if (!isRecord(cardSummary)) return null;

	return {
		primary_font: stringValue(cardSummary.primary_font),
	};
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}
