import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSiteProfileProposal, OrionSummary } from './types';
import { createSiteProfileProposalReviewCard, createSiteProfileReviewCard } from './review';

export function createSiteProfileSummaryMessage(
	summary: OrionSummary,
	labels: OrionLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: labels.summaryIntro,
		review: createSiteProfileReviewCard(summary, labels),
	};
}

export function createSiteProfileConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.confirmedReply,
	};
}

export function createSiteProfileEditMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.editReply,
	};
}

export function createSiteProfileProposalMessage(
	proposal: OrionSiteProfileProposal,
	labels: OrionLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: '',
		review: createSiteProfileProposalReviewCard(proposal, labels),
		actions: [
			{ id: 'apply_proposal', label: labels.applyProposal },
		],
	};
}

export function createSiteProfileApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applySuccess,
	};
}

export function createSiteProfileProposalErrorMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.proposalError,
	};
}

export function createSiteProfileApplyErrorMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applyError,
	};
}
