import type { OrionSummary } from '../../types';
import {
	SITE_PROFILE_MEDIA_CARD_KEY,
	type SiteProfileCard,
} from '../types';
import type { OrionSiteProfileMediaDraft } from './types';

export function mediaDraftFromSummary(summary: OrionSummary | null): OrionSiteProfileMediaDraft | null {
	if (!summary) return null;
	const cardSummary = mediaDraftFromModelInput(summary.model_input);
	if (cardSummary) return cardSummary;

	return {
		roles: stringList(summary.suggested_media_roles),
		collections: stringList(summary.suggested_collections),
	};
}

export function isMediaSummary(summary: OrionSummary | null): summary is OrionSummary {
	return Boolean(summary?.model_input && summary.model_input.card_key === SITE_PROFILE_MEDIA_CARD_KEY);
}

export const mediaCard: SiteProfileCard = {
	cardKey: SITE_PROFILE_MEDIA_CARD_KEY,
	title: 'Media',
	saveLabel: 'Save media plan',
	entryMessage:
		'You’re on Media. This card defines how images, files, and collections should be organized for the site.',
	successMessage: 'Media saved. We now have enough to review the full Site Profile setup.',
	nextCardKey: null,
	draftFromSummary: mediaDraftFromSummary,
	isSummary: isMediaSummary,
};

function mediaDraftFromModelInput(value: unknown): OrionSiteProfileMediaDraft | null {
	if (!isRecord(value)) return null;
	const cardSummary = value.card_summary;
	if (!isRecord(cardSummary)) return null;

	return {
		roles: stringList(cardSummary.roles ?? cardSummary.suggested_media_roles),
		collections: stringList(cardSummary.collections ?? cardSummary.suggested_collections),
	};
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringList(value: unknown): string[] {
	return Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string') : [];
}
