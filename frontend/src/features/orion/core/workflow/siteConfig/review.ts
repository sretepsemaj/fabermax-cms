import type { OrionLabels, OrionReviewCard } from '../../types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from './types';
import { humanizeToken, humanValueOrEmpty } from '../shared/display';
import { listValue, stringValue } from '../shared/text';

function displayPatchValue(value: string | string[] | null, empty: string): string | string[] {
	if (Array.isArray(value)) return value.length ? value.map(humanizeToken) : [empty];
	return humanValueOrEmpty(value ? humanizeToken(value) : '', empty);
}

function listOrEmpty(values: string[], empty: string): string[] {
	const cleaned = values.map(humanizeToken).filter(Boolean);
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
	return labels[value] || humanizeToken(value);
}

function missingFieldsOrEmpty(values: string[], empty: string): string[] {
	const cleaned = values.map(siteSettingFieldLabel).filter(Boolean);
	return cleaned.length ? cleaned : [empty];
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function listFromRecord(value: unknown): string[] {
	return listValue(value).filter(Boolean);
}

function summaryFromProposal(proposal: OrionSiteProposal): Partial<OrionSiteSummary> {
	const summary = proposal.metadata?.orion_summary;
	if (!isRecord(summary)) return {};

	return {
		site_name: stringValue(summary.site_name),
		short_description: stringValue(summary.short_description),
		logo_preference: stringValue(summary.logo_preference),
		logo_path: stringValue(summary.logo_path),
		logo_alt_text: stringValue(summary.logo_alt_text),
		site_name_font: stringValue(summary.site_name_font),
		brand_font: stringValue(summary.brand_font),
		style_words: listFromRecord(summary.style_words),
		color_preferences: listFromRecord(summary.color_preferences),
		font_preference: stringValue(summary.font_preference),
		primary_font: stringValue(summary.primary_font),
		nav_font: stringValue(summary.nav_font),
		primary_color: stringValue(summary.primary_color),
		accent_color: stringValue(summary.accent_color),
		theme_mode: stringValue(summary.theme_mode),
		corner_style: stringValue(summary.corner_style),
		container_width: stringValue(summary.container_width),
		content_width: stringValue(summary.content_width),
		card_radius: stringValue(summary.card_radius),
		button_radius: stringValue(summary.button_radius),
		input_radius: stringValue(summary.input_radius),
		seo_title: stringValue(summary.seo_title),
		seo_description: stringValue(summary.seo_description),
	};
}

function siteConfigDescription(summary: OrionSiteSummary, empty: string): string {
	if (summary.short_description.trim()) return summary.short_description.trim();
	if (summary.seo_description.trim()) return summary.seo_description.trim();

	const style = summary.style_words.map(humanizeToken).join(', ');
	if (style && summary.site_name.trim()) return `${summary.site_name.trim()} with a ${style.toLowerCase()} feel.`;
	if (summary.site_name.trim()) return `${summary.site_name.trim()} site identity.`;
	return empty;
}

function summaryLogoValue(summary: OrionSiteSummary, empty: string): string {
	if (summary.logo_preference === 'no_logo') return 'No logo';
	if (summary.logo_path.trim()) return summary.logo_path.trim();
	if (summary.logo_preference.trim()) return humanizeToken(summary.logo_preference);
	return empty;
}

function themeModeLabel(value: string, empty: string): string {
	return humanValueOrEmpty(humanizeToken(value), empty);
}

function layoutValue(summary: Partial<OrionSiteSummary>, empty: string): string[] {
	const values = [summary.container_width, summary.content_width].filter(
		(value): value is string => typeof value === 'string' && Boolean(value.trim()),
	);
	return values.length ? values : [empty];
}

function radiusValue(summary: Partial<OrionSiteSummary>, empty: string): string[] {
	const values = [summary.card_radius, summary.button_radius, summary.input_radius].filter(
		(value): value is string => typeof value === 'string' && Boolean(value.trim()),
	);
	return values.length ? values : [empty];
}

export function createSiteConfigReviewCard(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionReviewCard {
	const sections = [
		{
			title: 'Branding',
			rows: [
				{
					label: labels.siteSummaryName,
					value: humanValueOrEmpty(summary.site_name, labels.summaryEmpty),
				},
				{
					label: labels.siteSummaryLogo,
					value: summaryLogoValue(summary, labels.summaryEmpty),
				},
				{
					label: 'Logo alt text',
					value: humanValueOrEmpty(summary.logo_alt_text, labels.summaryEmpty),
				},
			],
		},
		{
			title: 'Typography',
			rows: [
				{
					label: labels.siteSummaryFont,
					value: humanValueOrEmpty(summary.primary_font || summary.font_preference, labels.summaryEmpty),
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
					label: 'Theme mode',
					value: themeModeLabel(summary.theme_mode, labels.summaryEmpty),
				},
			],
		},
		{
			title: 'Components',
			rows: [
				{
					label: 'Layout widths',
					value: layoutValue(summary, labels.summaryEmpty),
				},
				{
					label: 'Corner radius',
					value: radiusValue(summary, labels.summaryEmpty),
				},
			],
		},
		{
			title: labels.siteSummarySeoTitle,
			rows: [
				{
					label: labels.siteSummarySeoTitle,
					value: humanValueOrEmpty(summary.seo_title, labels.summaryEmpty),
				},
				{
					label: labels.siteSummarySeoDescription,
					value: humanValueOrEmpty(summary.seo_description, labels.summaryEmpty),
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
		title: humanValueOrEmpty(summary.site_name, labels.summaryEmpty),
		description: siteConfigDescription(summary, labels.summaryEmpty),
		sections,
	};
}

export function createSiteConfigProposalReviewCard(
	proposal: OrionSiteProposal,
	labels: OrionLabels,
): OrionReviewCard {
	const summary = summaryFromProposal(proposal);
	const theme = isRecord(proposal.theme) ? proposal.theme : {};
	const layout = isRecord(theme.layout) ? theme.layout : {};
	const radius = isRecord(theme.radius) ? theme.radius : {};

	return {
		eyebrow: labels.siteProposalIntro,
		title: humanValueOrEmpty(proposal.site_name, labels.summaryEmpty),
		description: humanValueOrEmpty(proposal.default_seo_description || proposal.agent_notes, labels.summaryEmpty),
		sections: [
			{
				title: 'Branding',
				rows: [
					{
						label: labels.siteSummaryName,
						value: humanValueOrEmpty(proposal.site_name, labels.summaryEmpty),
					},
					{
						label: labels.siteSummaryLogo,
						value: humanValueOrEmpty(proposal.logo_path || summary.logo_preference || '', labels.summaryEmpty),
					},
					{
						label: 'Site name font',
						value: humanValueOrEmpty(proposal.site_name_font, labels.summaryEmpty),
					},
				],
			},
			{
				title: 'Typography',
				rows: [
					{
						label: 'Primary font',
						value: humanValueOrEmpty(proposal.primary_font, labels.summaryEmpty),
					},
					{
						label: 'Brand font',
						value: humanValueOrEmpty(proposal.site_name_font, labels.summaryEmpty),
					},
					{
						label: 'Nav font',
						value: humanValueOrEmpty(proposal.nav_font, labels.summaryEmpty),
					},
				],
			},
			{
				title: labels.siteProposalTheme,
				rows: [
					{
						label: labels.siteSummaryColors,
						value: listOrEmpty(summary.color_preferences || [], labels.summaryEmpty),
					},
					{
						label: 'Theme mode',
						value: themeModeLabel(stringValue(summary.theme_mode), labels.summaryEmpty),
					},
				],
			},
			{
				title: 'Components',
				rows: [
					{
						label: 'Layout widths',
						value: [
							stringValue(layout.container_width) || labels.summaryEmpty,
							stringValue(layout.content_width) || labels.summaryEmpty,
						],
					},
					{
						label: 'Corner radius',
						value: [
							stringValue(radius.card) || labels.summaryEmpty,
							stringValue(radius.button) || labels.summaryEmpty,
							stringValue(radius.input) || labels.summaryEmpty,
						],
					},
				],
			},
			{
				title: labels.siteSummarySeoTitle,
				rows: [
					{
						label: labels.siteSummarySeoTitle,
						value: humanValueOrEmpty(proposal.default_seo_title, labels.summaryEmpty),
					},
					{
						label: labels.siteSummarySeoDescription,
						value: humanValueOrEmpty(proposal.default_seo_description, labels.summaryEmpty),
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
					label: change.label || humanizeToken(change.field),
					value: displayPatchValue(change.suggested_value, labels.summaryEmpty),
				},
				{
					label: 'Reason',
					value: humanValueOrEmpty(change.reason, labels.summaryEmpty),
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
