import type { OrionMessage } from '../../types';
import type { OrionSiteProfileLabels } from '../../../admin/assistant/siteProfile/context/labels';
import type { OrionSiteProfileWorkflowLabels } from './labels';
import type { OrionSiteProfileProposal, OrionSummary } from './types';
import { getSiteProfileCardForSummary } from './cards';
import { createSiteProfileProposalReviewCard, createSiteProfileReviewCard } from './review';

export function createSiteProfileSummaryMessage(
	summary: OrionSummary,
	labels: OrionSiteProfileLabels & OrionSiteProfileWorkflowLabels,
): OrionMessage {
	const card = getSiteProfileCardForSummary(summary);
	return {
		role: 'assistant',
		text: '',
		review: createSiteProfileReviewCard(summary, labels),
		actions: [
			{ id: 'confirm_summary', label: card.applyLabel },
			{ id: 'edit_summary', label: labels.editSummary },
		],
	};
}

export function createSiteProfileConfirmedMessage(labels: OrionSiteProfileLabels): OrionMessage {
	return {
		role: 'assistant',
		text: 'Your Site Profile draft is now loaded into the admin page. Review it carefully.\n\nIf it looks right, use the SAVE SETTINGS button at the bottom of the page to continue to Step 02.',
	};
}

export function createSiteProfileEditMessage(labels: OrionSiteProfileLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.editReply,
	};
}

export function createSiteProfileProposalMessage(
	proposal: OrionSiteProfileProposal,
	labels: OrionSiteProfileLabels & OrionSiteProfileWorkflowLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: '',
		review: createSiteProfileProposalReviewCard(proposal, labels),
		actions: [
			{ id: 'apply_proposal', label: labels.applyProposal },
			{ id: 'edit_site_profile_site_type', label: labels.siteProfileEditSiteType },
			{ id: 'edit_site_profile_starter_pages', label: labels.siteProfileEditStarterPages },
		],
	};
}

export function createSiteProfileApplySuccessMessage(labels: OrionSiteProfileLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applySuccess,
		actions: [
			{
				id: 'route_to_step',
				label: labels.siteProfileContinueToSiteConfig,
				href: '/admin/site',
			},
		],
	};
}

export function createSiteProfileProposalErrorMessage(labels: OrionSiteProfileLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.proposalError,
	};
}

export function createSiteProfileApplyErrorMessage(labels: OrionSiteProfileLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applyError,
	};
}
