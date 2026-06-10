import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from './types';
import { createBrandingCardReview } from './cards/branding';
import { createComponentsCardReview } from './cards/components';
import { createSeoCardReview } from './cards/seo';
import { createThemeCardReview } from './cards/theme';
import { createTypographyCardReview } from './cards/typography';
import {
	createSiteConfigPatchReviewCard,
	createSiteConfigProposalReviewCard,
	createSiteConfigReviewCard,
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
		logo_alt_text: stringValue(cardSummary.logo_alt_text) || null,
	};
}

function typographyDraft(summary: OrionSiteSummary) {
	const modelInput = summary.model_input;
	if (!isRecord(modelInput) || modelInput.card_key !== 'typography') return null;
	const cardSummary = isRecord(modelInput) ? modelInput.card_summary : null;
	if (!isRecord(cardSummary)) return null;

	return {
		primary_font: stringValue(cardSummary.primary_font),
		brand_font: stringValue(cardSummary.brand_font) || null,
		nav_font: stringValue(cardSummary.nav_font) || null,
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

function componentsDraft(summary: OrionSiteSummary) {
	const modelInput = summary.model_input;
	if (!isRecord(modelInput) || modelInput.card_key !== 'components') return null;
	const cardSummary = isRecord(modelInput) ? modelInput.card_summary : null;
	if (!isRecord(cardSummary)) return null;

	return {
		container_width: stringValue(cardSummary.container_width) || null,
		content_width: stringValue(cardSummary.content_width) || null,
		card_radius: stringValue(cardSummary.card_radius) || null,
		button_radius: stringValue(cardSummary.button_radius) || null,
		input_radius: stringValue(cardSummary.input_radius) || null,
	};
}

function seoDraft(summary: OrionSiteSummary) {
	const modelInput = summary.model_input;
	if (!isRecord(modelInput) || modelInput.card_key !== 'seo') return null;
	const cardSummary = isRecord(modelInput) ? modelInput.card_summary : null;
	if (!isRecord(cardSummary)) return null;

	return {
		seo_title: stringValue(cardSummary.seo_title) || null,
		seo_description: stringValue(cardSummary.seo_description) || null,
	};
}

export function createSiteConfigSummaryMessage(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionMessage {
	const draft = brandingDraft(summary);
	if (draft) {
		return {
			role: 'assistant',
			text: '',
			review: createBrandingCardReview(draft, labels),
			actions: [{ id: 'confirm_summary', label: 'Apply branding' }],
		};
	}

	const typography = typographyDraft(summary);
	if (typography) {
		return {
			role: 'assistant',
			text: '',
			review: createTypographyCardReview(typography, labels),
			actions: [{ id: 'confirm_summary', label: 'Apply typography' }],
		};
	}

	const theme = themeDraft(summary);
	if (theme) {
		return {
			role: 'assistant',
			text: '',
			review: createThemeCardReview(theme, labels),
			actions: [{ id: 'confirm_summary', label: 'Apply theme' }],
		};
	}

	const components = componentsDraft(summary);
	if (components) {
		return {
			role: 'assistant',
			text: '',
			review: createComponentsCardReview(components, labels),
			actions: [{ id: 'confirm_summary', label: 'Apply components' }],
		};
	}

	const seo = seoDraft(summary);
	if (seo) {
		return {
			role: 'assistant',
			text: '',
			review: createSeoCardReview(seo, labels),
			actions: [{ id: 'confirm_summary', label: 'Apply SEO' }],
		};
	}

	return {
		role: 'assistant',
		text: '',
		review: createSiteConfigReviewCard(summary, labels),
	};
}

function themeModeValue(value: unknown): 'light' | 'dark' | '' {
	return value === 'light' || value === 'dark' ? value : '';
}

export function createSiteConfigConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.siteConfirmedReply,
	};
}

export function createSiteConfigProposalMessage(
	proposal: OrionSiteProposal | OrionSitePatchProposal,
	labels: OrionLabels,
): OrionMessage {
	if ('changes' in proposal) {
		return {
			role: 'assistant',
			text: '',
			review: createSiteConfigPatchReviewCard(proposal, labels),
			actions: [{ id: 'apply_proposal', label: labels.siteApplyProposal }],
		};
	}

	return {
		role: 'assistant',
		text: '',
		review: createSiteConfigProposalReviewCard(proposal, labels),
		actions: [{ id: 'apply_proposal', label: labels.siteApplyProposal }],
	};
}

export function createSiteConfigApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.siteApplySuccess,
	};
}
