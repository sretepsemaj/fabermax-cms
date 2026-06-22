import type { OrionReviewCard } from '../../types';
import type { OrionSiteConfigWorkflowLabels } from './labels';
import type { OrionSiteProposal, OrionSiteSummary } from './types';
import { createBrandingCardReview } from './cards/branding/review';
import { brandingDraftFromSiteSummary } from './cards/branding';
import { createTypographyCardReview } from './cards/typography/review';
import { typographyDraftFromSiteSummary } from './cards/typography';
import { createThemeCardReview } from './cards/theme/review';
import { themeDraftFromSiteSummary } from './cards/theme';
import { createComponentsCardReview } from './cards/components/review';
import { componentsDraftFromSiteSummary } from './cards/components';
import { createSeoCardReview } from './cards/seo/review';
import { seoDraftFromSiteSummary } from './cards/seo';

function currentCardKey(summary: OrionSiteSummary): string | null {
	return typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
}

export function createSiteConfigReviewCard(
	summary: OrionSiteSummary,
	_labels: OrionSiteConfigWorkflowLabels,
): OrionReviewCard {
	const cardKey = currentCardKey(summary);

	if (cardKey === 'typography') {
		return {
			...createTypographyCardReview(typographyDraftFromSiteSummary(summary)!, _labels),
			title: 'Typography Draft Ready',
			description: 'Review or edit the Typography area in the admin page. When it looks right, use APPLY on the card to continue.',
		};
	}

	if (cardKey === 'theme') {
		return {
			...createThemeCardReview(themeDraftFromSiteSummary(summary)!, _labels),
			title: 'Theme Draft Ready',
			description: 'Review or edit the Theme area in the admin page. When it looks right, use APPLY on the card to continue.',
		};
	}

	if (cardKey === 'components') {
		return {
			...createComponentsCardReview(componentsDraftFromSiteSummary(summary)!, _labels),
			title: 'Components Draft Ready',
			description: 'Review or edit the Components area in the admin page. When it looks right, use APPLY on the card to continue.',
		};
	}

	if (cardKey === 'seo') {
		return {
			...createSeoCardReview(seoDraftFromSiteSummary(summary)!, _labels),
			title: 'SEO Draft Ready',
			description: 'Review the SEO area in the admin page. If this draft looks right, click Apply SEO.',
		};
	}

	return {
		...createBrandingCardReview(brandingDraftFromSiteSummary(summary)!, _labels),
		title: 'Branding Draft Ready',
		description: 'Review or edit the Branding area in the admin page. When it looks right, use APPLY on the card to continue.',
	};
}

export function createSiteConfigProposalReviewCard(
	_proposal: OrionSiteProposal,
	labels: OrionSiteConfigWorkflowLabels,
): OrionReviewCard {
	return {
		eyebrow: labels.siteProposalIntro,
		title: 'Site Identity & Theme Draft Ready',
		description: 'Review the Site Identity & Theme area in the admin page. If this draft looks right, click Apply identity & theme.',
		sections: [],
	};
}
