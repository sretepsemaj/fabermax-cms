import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from './types';
import {
	createSiteSettingsPatchReviewCard,
	createSiteSettingsProposalReviewCard,
	createSiteSettingsReviewCard,
} from './review';

export function createSiteSettingsSummaryMessage(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: '',
		review: createSiteSettingsReviewCard(summary, labels),
	};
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
