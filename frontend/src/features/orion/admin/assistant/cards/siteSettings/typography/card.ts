import type { OrionSiteSummary } from '../../../../../core/workflow/siteConfig';
import type { OrionsiteConfigTypographyDraft } from '../../../../../core/workflow/siteConfig/cards/typography';
import type { SiteConfig } from '../../../../../../siteConfig/core/types';
import {
	SITE_SETTINGS_THEME_CARD_KEY,
	SITE_SETTINGS_TYPOGRAPHY_CARD_KEY,
	type siteConfigCard,
} from '../types';

export function typographyDraftFromSiteSummary(
	summary: OrionSiteSummary | null,
): OrionsiteConfigTypographyDraft | null {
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

export function typographyPatchFromSiteSummary(summary: OrionSiteSummary): Partial<SiteConfig> {
	const draft = typographyDraftFromSiteSummary(summary);
	if (!draft) return {};

	return {
		theme: {
			primary_font: draft.primary_font || null,
		},
	};
}

export const typographyCard: siteConfigCard = {
	cardKey: SITE_SETTINGS_TYPOGRAPHY_CARD_KEY,
	title: 'Typography',
	saveLabel: 'Save typography',
	entryMessage: 'You’re on Typography. This card controls the main font used for most site text.',
	successMessage: [
		'Typography saved. Now let’s choose the site color theme.',
		'',
		'This section controls the main colors for the website, including the page background, text, borders, and button colors.',
		'',
		'You only need to give me:',
		'1. One main color you like',
		'2. An optional accent color, if you want one',
		'3. Whether you want a light or dark theme',
		'',
		'I’ll use the site defaults to create a balanced color theme you can adjust before saving.',
	].join('\n'),
	nextCardKey: SITE_SETTINGS_THEME_CARD_KEY,
	draftFromSummary: typographyDraftFromSiteSummary,
	isSummary: isTypographySummary,
	patchFromSummary: typographyPatchFromSiteSummary,
};

function typographyDraftFromModelInput(value: unknown): OrionsiteConfigTypographyDraft | null {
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
