import type { OrionLabels, OrionReviewCard } from '../../../../types';
import type { OrionsiteConfigTypographyDraft } from './types';

function valueOrBlank(value: string | null | undefined, empty: string): string {
	return value?.trim() || empty;
}

export function createTypographyCardReview(
	draft: OrionsiteConfigTypographyDraft,
	labels: OrionLabels,
): OrionReviewCard {
	return {
		eyebrow: 'Typography',
		title: valueOrBlank(draft.primary_font, labels.summaryEmpty),
		description: 'This controls the main font used for most site text.',
		sections: [
			{
				title: 'Main site font',
				rows: [
					{
						label: 'Primary font',
						value: valueOrBlank(draft.primary_font, labels.summaryEmpty),
					},
				],
			},
		],
	};
}
