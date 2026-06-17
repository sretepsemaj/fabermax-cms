import type { OrionLabels, OrionReviewCard } from '../../types';
import type { OrionSiteProposal, OrionSiteSummary } from './types';

function currentCardKey(summary: OrionSiteSummary): string | null {
	return typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
}

export function createSiteConfigReviewCard(
	summary: OrionSiteSummary,
	_labels: OrionLabels,
): OrionReviewCard {
	const cardKey = currentCardKey(summary);

	if (cardKey === 'typography') {
		return {
			title: 'Typography Draft Ready',
			description: 'Review or edit the Typography area in the admin page. When it looks right, use Apply typography on the card to continue.',
			sections: [],
		};
	}

	if (cardKey === 'theme') {
		return {
			title: 'Theme Draft Ready',
			description: 'Review or edit the Theme area in the admin page. When it looks right, use Apply theme on the card to continue.',
			sections: [],
		};
	}

	if (cardKey === 'components') {
		return {
			title: 'Components Draft Ready',
			description: 'Review or edit the Components area in the admin page. When it looks right, use Apply components on the card to continue.',
			sections: [],
		};
	}

	if (cardKey === 'seo') {
		return {
			title: 'SEO Draft Ready',
			description: 'Review the SEO area in the admin page. If this draft looks right, click Apply SEO.',
			sections: [],
		};
	}

	return {
		title: 'Branding Draft Ready',
		description: 'Review or edit the Branding area in the admin page. When it looks right, use Apply branding on the card to continue.',
		sections: [],
	};
}

export function createSiteConfigProposalReviewCard(
	_proposal: OrionSiteProposal,
	labels: OrionLabels,
): OrionReviewCard {
	return {
		eyebrow: labels.siteProposalIntro,
		title: 'Site Identity & Theme Draft Ready',
		description: 'Review the Site Identity & Theme area in the admin page. If this draft looks right, click Apply identity & theme.',
		sections: [],
	};
}
