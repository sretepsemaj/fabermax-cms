import type { OrionLabels, OrionReviewCard } from '../../types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from './types';

function titleCaseToken(value: string): string {
	return value
		.replace(/[_-]+/g, ' ')
		.replace(/\s+/g, ' ')
		.trim()
		.replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function valueOrEmpty(value: string | null | undefined, empty: string): string {
	return value?.trim() || empty;
}

function displayPatchValue(value: string | string[] | null, empty: string): string | string[] {
	if (Array.isArray(value)) return value.length ? value.map(titleCaseToken) : [empty];
	return valueOrEmpty(value ? titleCaseToken(value) : '', empty);
}

function listOrEmpty(values: string[], empty: string): string[] {
	const cleaned = values.map(titleCaseToken).filter(Boolean);
	return cleaned.length ? cleaned : [empty];
}

function siteSettingFieldLabel(value: string): string {
	const labels: Record<string, string> = {
		site_name: 'Site name',
		short_description: 'Short description',
		logo_preference: 'Logo',
		style_words: 'Style words',
		color_preferences: 'Colors',
		font_preference: 'Font',
		corner_style: 'Corner style',
		seo_title: 'SEO title',
		seo_description: 'Search description',
	};
	return labels[value] || titleCaseToken(value);
}

function missingFieldsOrEmpty(values: string[], empty: string): string[] {
	const cleaned = values.map(siteSettingFieldLabel).filter(Boolean);
	return cleaned.length ? cleaned : [empty];
}

function summaryCornerStyle(summary: OrionSiteSummary): string {
	return typeof summary.corner_style === 'string' ? summary.corner_style : '';
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function listFromRecord(value: unknown): string[] {
	if (!Array.isArray(value)) return [];
	return value.filter((item): item is string => typeof item === 'string' && Boolean(item.trim()));
}

function summaryFromProposal(proposal: OrionSiteProposal): Partial<OrionSiteSummary> {
	const summary = proposal.metadata?.orion_summary;
	if (!isRecord(summary)) return {};

	return {
		color_preferences: listFromRecord(summary.color_preferences),
		font_preference: typeof summary.font_preference === 'string' ? summary.font_preference : '',
		corner_style: typeof summary.corner_style === 'string' ? summary.corner_style : '',
	};
}

function siteConfigDescription(summary: OrionSiteSummary, empty: string): string {
	if (summary.short_description.trim()) return summary.short_description.trim();

	const style = summary.style_words.map(titleCaseToken).join(', ');
	if (style && summary.site_name.trim()) return `${summary.site_name.trim()} with a ${style.toLowerCase()} feel.`;
	if (summary.site_name.trim()) return `${summary.site_name.trim()} site identity.`;
	return empty;
}

export function createSiteConfigReviewCard(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionReviewCard {
	const sections = [
		{
			title: labels.siteSummaryStyle,
			rows: [
				{
					label: '',
					value: listOrEmpty(summary.style_words, labels.summaryEmpty),
				},
			],
		},
		{
			title: labels.siteProposalTheme,
			rows: [
				{
					label: labels.siteSummaryColors,
					value: listOrEmpty(summary.color_preferences, labels.summaryEmpty),
				},
				{
					label: labels.siteSummaryLogo,
					value: valueOrEmpty(summary.logo_preference, labels.summaryEmpty),
				},
				{
					label: labels.siteSummaryFont,
					value: valueOrEmpty(summary.font_preference, labels.summaryEmpty),
				},
				{
					label: 'Corner style',
					value: valueOrEmpty(titleCaseToken(summaryCornerStyle(summary)), labels.summaryEmpty),
				},
			],
		},
		{
			title: labels.siteSummarySeoTitle,
			rows: [
				{
					label: labels.siteSummarySeoTitle,
					value: valueOrEmpty(summary.seo_title, labels.summaryEmpty),
				},
				{
					label: labels.siteSummarySeoDescription,
					value: valueOrEmpty(summary.seo_description, labels.summaryEmpty),
				},
			],
		},
	];

	if (summary.missing_fields.length) {
		sections.push({
			title: labels.summaryMissing,
			rows: [
				{
					label: '',
					value: missingFieldsOrEmpty(summary.missing_fields, labels.summaryEmpty),
				},
			],
		});
	}

	return {
		eyebrow: labels.siteSummaryIntro,
		title: valueOrEmpty(summary.site_name, labels.summaryEmpty),
		description: siteConfigDescription(summary, labels.summaryEmpty),
		sections,
	};
}

export function createSiteConfigProposalReviewCard(
	proposal: OrionSiteProposal,
	labels: OrionLabels,
): OrionReviewCard {
	const summary = summaryFromProposal(proposal);
	const colors = listOrEmpty(summary.color_preferences || [], labels.summaryEmpty);
	const cornerStyle = valueOrEmpty(titleCaseToken(summary.corner_style || ''), labels.summaryEmpty);

	return {
		eyebrow: labels.siteProposalIntro,
		title: valueOrEmpty(proposal.site_name, labels.summaryEmpty),
		description: valueOrEmpty(proposal.default_seo_description || proposal.agent_notes, labels.summaryEmpty),
		sections: [
			{
				title: labels.siteProposalTheme,
				rows: [
					{
						label: labels.siteSummaryColors,
						value: colors,
					},
					{
						label: labels.siteSummaryFont,
						value: valueOrEmpty(summary.font_preference || proposal.primary_font, labels.summaryEmpty),
					},
					{
						label: 'Corner style',
						value: cornerStyle,
					},
				],
			},
			{
				title: labels.siteSummarySeoTitle,
				rows: [
					{
						label: labels.siteSummarySeoTitle,
						value: valueOrEmpty(proposal.default_seo_title, labels.summaryEmpty),
					},
					{
						label: labels.siteSummarySeoDescription,
						value: valueOrEmpty(proposal.default_seo_description, labels.summaryEmpty),
					},
				],
			},
		],
	};
}

export function createSiteConfigPatchReviewCard(
	patch: OrionSitePatchProposal,
	labels: OrionLabels,
): OrionReviewCard {
	const rows = patch.changes.length
		? patch.changes.flatMap((change) => [
				{
					label: change.label || titleCaseToken(change.field),
					value: displayPatchValue(change.suggested_value, labels.summaryEmpty),
				},
				{
					label: 'Reason',
					value: valueOrEmpty(change.reason, labels.summaryEmpty),
				},
			])
		: [
				{
					label: '',
					value: 'I could not find a specific saved setting to patch.',
				},
			];

	return {
		eyebrow: 'Ready to update Site Identity & Theme',
		title: patch.changes.length === 1 ? patch.changes[0].label : 'Site Identity & Theme changes',
		description: 'Orion will apply only the setting changes listed below.',
		sections: [
			{
				title: 'Changes',
				rows,
			},
		],
	};
}
