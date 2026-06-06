import type { OrionLabels, OrionReviewCard } from '../../types';
import type { OrionSiteProfileProposal, OrionSummary } from './types';
import { humanizeToken, humanValueOrEmpty } from '../shared/display';

function setupDescription(summary: OrionSummary): string {
	const work = summary.work.trim();
	const siteType = humanValueOrEmpty(summary.site_type, '');
	if (work && siteType) return `${siteType} site for ${work}.`;
	if (work) return `Website for ${work}.`;
	if (siteType) return `${siteType} website.`;
	return '';
}

function humanList(values: string[], empty: string): string[] {
	const humanized = values.map(humanizeToken).filter(Boolean);
	return humanized.length ? humanized : [empty];
}

export function createSiteProfileReviewCard(
	summary: OrionSummary,
	labels: OrionLabels,
): OrionReviewCard {
	const sections = [
		{
			title: labels.summaryDefaultPages,
			rows: [
				{
					label: '',
					value: humanList(summary.suggested_default_pages, labels.summaryEmpty),
				},
			],
		},
		{
			title: labels.summaryMediaSection,
			rows: [
				{
					label: labels.summaryMediaRoles,
					value: humanList(summary.suggested_media_roles, labels.summaryEmpty),
				},
				{
					label: labels.summaryCollections,
					value: humanList(summary.suggested_collections, labels.summaryEmpty),
				},
			],
		},
	];

	if (summary.missing_fields.length) {
		sections.push({
			title: labels.summaryMissing,
			rows: [
				{
					label: labels.summaryMissing,
					value: humanList(summary.missing_fields, labels.summaryEmpty),
				},
			],
		});
	}

	return {
		title: humanValueOrEmpty(summary.suggested_profile_key, labels.summaryEmpty),
		description: setupDescription(summary) || labels.summaryEmpty,
		sections,
	};
}

export function createSiteProfileProposalReviewCard(
	proposal: OrionSiteProfileProposal,
	labels: OrionLabels,
): OrionReviewCard {
	return {
		eyebrow: labels.proposalIntro,
		title: humanValueOrEmpty(proposal.label || proposal.profile_key, labels.summaryEmpty),
		description: proposal.description.trim() || labels.summaryEmpty,
		sections: [
			{
				title: labels.summaryDefaultPages,
				rows: [
					{
						label: '',
						value: humanList(
							proposal.default_pages.map((page) => page.title),
							labels.summaryEmpty,
						),
					},
				],
			},
			{
				title: labels.summaryMediaSection,
				rows: [
					{
						label: labels.summaryMediaRoles,
						value: humanList(proposal.media_vocabulary.roles, labels.summaryEmpty),
					},
					{
						label: labels.summaryCollections,
						value: humanList(proposal.media_vocabulary.collections, labels.summaryEmpty),
					},
				],
			},
		],
	};
}
