import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSiteProposal, OrionSiteSummary } from './types';
import { getSiteConfigCardForSummary } from './cards';
import {
	createSiteConfigProposalReviewCard,
	createSiteConfigReviewCard,
} from './review';

export function createSiteConfigSummaryMessage(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionMessage {
	const card = getSiteConfigCardForSummary(summary);
	const usesCardOwnedApply =
		card.cardKey === 'branding' ||
		card.cardKey === 'typography' ||
		card.cardKey === 'theme' ||
		card.cardKey === 'components';
	return {
		role: 'assistant',
		text: '',
		review: createSiteConfigReviewCard(summary, labels),
		actions: usesCardOwnedApply
			? [{ id: 'edit_summary', label: labels.editSummary }]
			: [
				{ id: 'confirm_summary', label: card.saveLabel },
				{ id: 'edit_summary', label: labels.editSummary },
			],
	};
}

export function createSiteConfigConfirmedMessage(_labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: 'Your Site Identity & Theme draft is now loaded into the admin page. Review it carefully.\n\nIf it looks right, use the SAVE SETTINGS button at the bottom of the page to continue to Step 03: Header & Navigation.',
	};
}

export function createSiteConfigProposalMessage(
	proposal: OrionSiteProposal,
	labels: OrionLabels,
): OrionMessage {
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
		actions: [
			{
				id: 'route_to_step',
				label: labels.siteConfigContinueToHeaderNav,
				href: '/admin/headerNav',
			},
		],
	};
}
