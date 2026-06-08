import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSiteProfileProposal, OrionSummary } from './types';
import { getSiteProfileCardForSummary } from './cards';
import { createSiteProfileProposalReviewCard, createSiteProfileReviewCard } from './review';

export function createSiteProfileSummaryMessage(
	summary: OrionSummary,
	labels: OrionLabels,
): OrionMessage {
	const card = getSiteProfileCardForSummary(summary);
	return {
		role: 'assistant',
		text: '',
		review: createSiteProfileReviewCard(summary, labels),
		actions: [
			{ id: 'confirm_summary', label: card.saveLabel },
			{ id: 'edit_summary', label: labels.editSummary },
		],
	};
}

export function createSiteProfileConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: 'Here is the full Site Profile I’m ready to save. Review it, or edit any section before applying.',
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
			{ id: 'edit_site_profile_site_type', label: 'Edit Site Type' },
			{ id: 'edit_site_profile_starter_pages', label: 'Edit Starter Pages' },
			{ id: 'edit_site_profile_media', label: 'Edit Media' },
		],
	};
}

export function createSiteProfileApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applySuccess,
		actions: [
			{
				id: 'route_to_step',
				label: 'Continue to Site Identity & Theme',
				href: '/admin/site',
			},
		],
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
