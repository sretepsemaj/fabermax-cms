import type { OrionSummary } from '../../../../../core/workflow/siteProfile';
import type { OrionSiteProfileSiteTypeDraft } from '../../../../../core/workflow/siteProfile/cards/siteType';
import {
	SITE_PROFILE_SITE_TYPE_CARD_KEY,
	SITE_PROFILE_STARTER_PAGES_CARD_KEY,
	type SiteProfileCard,
} from '../types';

export function siteTypeDraftFromSummary(summary: OrionSummary | null): OrionSiteProfileSiteTypeDraft | null {
	if (!summary) return null;
	const cardSummary = siteTypeDraftFromModelInput(summary.model_input);
	if (cardSummary) return cardSummary;

	return {
		site_type: summary.site_type || '',
		business_type: summary.business_type || '',
		primary_work: summary.work || '',
		audience: summary.audience || '',
	};
}

export function isSiteTypeSummary(summary: OrionSummary | null): summary is OrionSummary {
	return Boolean(summary?.model_input && summary.model_input.card_key === SITE_PROFILE_SITE_TYPE_CARD_KEY);
}

export const siteTypeCard: SiteProfileCard = {
	cardKey: SITE_PROFILE_SITE_TYPE_CARD_KEY,
	title: 'Site Type',
	saveLabel: 'Save site type',
	entryMessage:
		'You’re on Site Type. This card defines what kind of website this is, what the business or project does, and who it is for.',
	successMessage: 'Site Type saved. Next, let’s choose the starter pages and templates for the site.',
	nextCardKey: SITE_PROFILE_STARTER_PAGES_CARD_KEY,
	draftFromSummary: siteTypeDraftFromSummary,
	isSummary: isSiteTypeSummary,
};

function siteTypeDraftFromModelInput(value: unknown): OrionSiteProfileSiteTypeDraft | null {
	if (!isRecord(value)) return null;
	const cardSummary = value.card_summary;
	if (!isRecord(cardSummary)) return null;

	return {
		site_type: stringValue(cardSummary.site_type),
		business_type: stringValue(cardSummary.business_type),
		primary_work: stringValue(cardSummary.primary_work) || stringValue(cardSummary.work),
		audience: stringValue(cardSummary.audience),
	};
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}
