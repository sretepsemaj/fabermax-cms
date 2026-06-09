import type { OrionLabels, OrionReviewCard } from '../../types';
import type { OrionSiteProfileProposal, OrionSummary } from './types';
import { humanizeToken, humanValueOrEmpty } from '../shared/display';

function cleanSiteTypePhrase(value: string): string {
	return value.trim().replace(/\s+(site|website)$/i, '').trim();
}

function setupDescription(summary: OrionSummary): string {
	const primaryWork = summary.primary_work.trim();
	const siteType = humanValueOrEmpty(summary.site_type, '');
	const siteTypePhrase = cleanSiteTypePhrase(siteType);
	if (primaryWork && siteTypePhrase) return `${siteTypePhrase} site for ${primaryWork}.`;
	if (primaryWork) return `Website for ${primaryWork}.`;
	if (siteTypePhrase) return `${siteTypePhrase} website.`;
	return '';
}

function humanList(values: string[], empty: string): string[] {
	const humanized = values.map(humanizeToken).filter(Boolean);
	return humanized.length ? humanized : [empty];
}

function currentCardKey(summary: OrionSummary): string | null {
	return typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
}

export function createSiteProfileReviewCard(
	summary: OrionSummary,
	labels: OrionLabels,
): OrionReviewCard {
	const cardKey = currentCardKey(summary);

	if (cardKey === 'site_type') {
		return {
			title: 'Site Type',
			description: setupDescription(summary) || labels.summaryEmpty,
			sections: [
				{
					title: labels.siteProfileSetupSection,
					rows: [
						{ label: 'Site type', value: humanValueOrEmpty(summary.site_type, labels.summaryEmpty) },
						{ label: 'Business type', value: humanValueOrEmpty(summary.business_type, labels.summaryEmpty) },
						{ label: 'Primary work', value: humanValueOrEmpty(summary.primary_work, labels.summaryEmpty) },
						{ label: 'Audience', value: humanValueOrEmpty(summary.audience, labels.summaryEmpty) },
					],
				},
				...(summary.missing_fields.length ? [{
					title: labels.summaryMissing,
					rows: [
						{ label: labels.summaryMissing, value: humanList(summary.missing_fields, labels.summaryEmpty) },
					],
				}] : []),
			],
		};
	}

	if (cardKey === 'starter_pages') {
		return {
			title: 'Starter Pages',
			description: 'These are the first top-navigation pages Orion will prepare for the site launch.',
			sections: [
				{
					title: labels.siteProfilePagesSection,
					rows: [
						{ label: labels.siteProfileNavigationPages, value: humanList(summary.suggested_default_pages, labels.summaryEmpty) },
						{ label: 'Templates', value: humanList(summary.suggested_templates, labels.summaryEmpty) },
					],
				},
			],
		};
	}


	return {
		title: humanValueOrEmpty(summary.suggested_profile_key, labels.summaryEmpty),
		description: setupDescription(summary) || labels.summaryEmpty,
		sections: [
			{
				title: labels.summaryDefaultPages,
				rows: [
					{
						label: '',
						value: humanList(summary.suggested_default_pages, labels.summaryEmpty),
					},
				],
			},
			...(summary.missing_fields.length ? [{
				title: labels.summaryMissing,
				rows: [
					{
						label: labels.summaryMissing,
						value: humanList(summary.missing_fields, labels.summaryEmpty),
					},
				],
			}] : []),
		],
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
				title: labels.siteProfileSetupSection,
				rows: [
					{
						label: labels.proposalProfileKey,
						value: humanValueOrEmpty(proposal.profile_key, labels.summaryEmpty),
					},
					{
						label: labels.proposalTemplates,
						value: humanList(proposal.enabled_templates, labels.summaryEmpty),
					},
				],
			},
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
			...(proposal.agent_notes.trim() ? [{
				title: labels.proposalNotes,
				rows: [
					{
						label: labels.proposalNotes,
						value: proposal.agent_notes.trim(),
					},
				],
			}] : []),
		],
	};
}
