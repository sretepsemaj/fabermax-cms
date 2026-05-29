import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSiteProposal, OrionSiteSummary } from './types';

function valueOrEmpty(value: string, empty: string): string {
	return value.trim() || empty;
}

function listOrEmpty(values: string[], empty: string): string {
	return values.length ? values.join(', ') : empty;
}

export function createSiteSettingsSummaryMessage(
	summary: OrionSiteSummary,
	labels: OrionLabels,
): OrionMessage {
	const lines = [
		labels.siteSummaryIntro,
		'',
		`${labels.siteSummaryName}: ${valueOrEmpty(summary.site_name, labels.summaryEmpty)}`,
		`${labels.siteSummaryDescription}: ${valueOrEmpty(summary.short_description, labels.summaryEmpty)}`,
		`${labels.siteSummaryLogo}: ${valueOrEmpty(summary.logo_preference, labels.summaryEmpty)}`,
		`${labels.siteSummaryStyle}: ${listOrEmpty(summary.style_words, labels.summaryEmpty)}`,
		`${labels.siteSummaryColors}: ${listOrEmpty(summary.color_preferences, labels.summaryEmpty)}`,
		`${labels.siteSummaryFont}: ${valueOrEmpty(summary.font_preference, labels.summaryEmpty)}`,
		`${labels.siteSummarySeoTitle}: ${valueOrEmpty(summary.seo_title, labels.summaryEmpty)}`,
		`${labels.siteSummarySeoDescription}: ${valueOrEmpty(summary.seo_description, labels.summaryEmpty)}`,
	];

	if (summary.missing_fields.length) {
		lines.push('', `${labels.summaryMissing}: ${summary.missing_fields.join(', ')}`);
	}

	return {
		role: 'assistant',
		text: lines.join('\n'),
		actions: [
			{ id: 'confirm_summary', label: labels.confirmSummary },
			{ id: 'edit_summary', label: labels.editSummary },
		],
	};
}

export function createSiteSettingsConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.siteConfirmedReply,
	};
}

export function createSiteSettingsProposalMessage(
	proposal: OrionSiteProposal,
	labels: OrionLabels,
): OrionMessage {
	const theme = proposal.theme ? 'Theme colors prepared' : labels.summaryEmpty;
	const lines = [
		labels.siteProposalIntro,
		'',
		`${labels.siteProposalName}: ${valueOrEmpty(proposal.site_name, labels.summaryEmpty)}`,
		`${labels.siteProposalFont}: ${valueOrEmpty(proposal.primary_font || '', labels.summaryEmpty)}`,
		`${labels.siteProposalTheme}: ${theme}`,
		`${labels.siteProposalSeoTitle}: ${valueOrEmpty(proposal.default_seo_title || '', labels.summaryEmpty)}`,
		`${labels.siteProposalSeoDescription}: ${valueOrEmpty(proposal.default_seo_description || '', labels.summaryEmpty)}`,
		`${labels.siteProposalNotes}: ${valueOrEmpty(proposal.agent_notes, labels.summaryEmpty)}`,
	];

	return {
		role: 'assistant',
		text: lines.join('\n'),
		actions: [
			{ id: 'apply_proposal', label: labels.siteApplyProposal },
			{ id: 'edit_summary', label: labels.editSummary },
		],
	};
}

export function createSiteSettingsApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.siteApplySuccess,
	};
}
