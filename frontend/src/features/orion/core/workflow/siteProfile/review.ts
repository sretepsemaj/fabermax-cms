import type { OrionReviewCard } from '../../types';
import type { OrionSiteProfileWorkflowLabels } from './labels';
import type { OrionSiteProfileProposal, OrionSummary } from './types';

function currentCardKey(summary: OrionSummary): string | null {
	return typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
}

export function createSiteProfileReviewCard(
	summary: OrionSummary,
	_labels: OrionSiteProfileWorkflowLabels,
): OrionReviewCard {
	const cardKey = currentCardKey(summary);

	if (cardKey === 'starter_pages') {
		return {
			title: 'Starter Pages Draft Ready',
			description: 'Review the Starter Pages area in the admin page. If this draft looks right, click Apply starter pages.',
			sections: [],
		};
	}

	return {
		title: 'Site Profile Type Draft Ready',
		description: 'Review the Site Profile Type area in the admin page. If this matches what you want, click Apply site type.',
		sections: [],
	};
}

export function createSiteProfileProposalReviewCard(
	_proposal: OrionSiteProfileProposal,
	labels: OrionSiteProfileWorkflowLabels,
): OrionReviewCard {
	return {
		eyebrow: labels.proposalIntro,
		title: 'Site Profile Draft Ready',
		description: 'Review the Site Profile area in the admin page. If this draft looks right, click Apply site profile.',
		sections: [],
	};
}
