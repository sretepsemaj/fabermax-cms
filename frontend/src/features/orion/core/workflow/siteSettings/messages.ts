import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from './types';
import { createBrandingCardReview } from './cards/branding';
import { createThemeCardReview } from './cards/theme';
import { createTypographyCardReview } from './cards/typography';
import {
	createSiteSettingsPatchReviewCard,
	createSiteSettingsProposalReviewCard,
	createSiteSettingsReviewCard,
} from './review';

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}

function brandingDraft(summary: OrionSiteSummary) {
	const modelInput = summary.model_input;
	if (!isRecord(modelInput) || modelInput.card_key !== 'branding') return null;
	const cardSummary = isRecord(modelInput) ? modelInput.card_summary : null;
	if (!isRecord(cardSummary)) return null;

	return {
		site_name: stringValue(cardSummary.site_name),
		logo_path: stringValue(cardSummary.logo_path) || null,
		site_name_font: stringValue(cardSummary.site_name_font) || null,
	};
}

function typographyDraft(summary: OrionSiteSummary) {
	const modelInput = summary.model_input;
	if (!isRecord(modelInput) || modelInput.card_key !== 'typography') return null;
	const cardSummary = isRecord(modelInput) ? modelInput.card_summary : null;
	if (!isRecord(cardSummary)) return null;

	return {
		primary_font: stringValue(cardSummary.primary_font),
	};
}

function themeDraft(summary: OrionSiteSummary) {
	const modelInput = summary.model_input;
	if (!isRecord(modelInput) || modelInput.card_key !== 'theme') return null;
	const cardSummary = isRecord(modelInput) ? modelInput.card_summary : null;
	if (!isRecord(cardSummary)) return null;

	return {
		primary_color: stringValue(cardSummary.primary_color),
		accent_color: stringValue(cardSummary.accent_color),
		theme_mode: themeModeValue(cardSummary.theme_mode),
	};
}

export function createSiteSettingsSummaryMessage(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionMessage {
	const draft = brandingDraft(summary);
	if (draft) {
		return {
			role: 'assistant',
			text: '',
			review: createBrandingCardReview(draft, labels),
			actions: [
				{ id: 'confirm_summary', label: 'Save branding' },
			],
		};
	}

	const typography = typographyDraft(summary);
	if (typography) {
		return {
			role: 'assistant',
			text: '',
			review: createTypographyCardReview(typography, labels),
			actions: [
				{ id: 'confirm_summary', label: 'Save typography' },
			],
		};
	}

	const theme = themeDraft(summary);
	if (theme) {
		return {
			role: 'assistant',
			text: '',
			review: createThemeCardReview(theme, labels),
			actions: [
				{ id: 'confirm_summary', label: 'Save theme' },
			],
		};
	}

	return {
		role: 'assistant',
		text: '',
		review: createSiteSettingsReviewCard(summary, labels),
	};
}

function themeModeValue(value: unknown): 'light' | 'dark' | '' {
	return value === 'light' || value === 'dark' ? value : '';
}

export function createSiteSettingsConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.siteConfirmedReply,
	};
}

export function createSiteSettingsProposalMessage(
	proposal: OrionSiteProposal | OrionSitePatchProposal,
	labels: OrionLabels,
): OrionMessage {
	if ('changes' in proposal) {
		return {
			role: 'assistant',
			text: '',
			review: createSiteSettingsPatchReviewCard(proposal, labels),
			actions: [
				{ id: 'apply_proposal', label: labels.siteApplyProposal },
			],
		};
	}

	return {
		role: 'assistant',
		text: '',
		review: createSiteSettingsProposalReviewCard(proposal, labels),
		actions: [
			{ id: 'apply_proposal', label: labels.siteApplyProposal },
		],
	};
}

export function createSiteSettingsApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.siteApplySuccess,
	};
}
