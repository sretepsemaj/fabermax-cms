import type {
	OrionLabels,
	OrionMessage,
	OrionPageContext,
	OrionSiteProposal,
	OrionSiteProfileProposal,
	OrionSiteSummary,
	OrionSummary,
	OrionWorkflowDomain,
	OrionWorkflowProposal,
	OrionWorkflowSummary,
} from './types';

export function createSeedMessage(context: OrionPageContext): OrionMessage {
	return {
		role: 'assistant',
		text: `${context.step}: ${context.title}\n\n${context.prompt}`,
	};
}

function valueOrEmpty(value: string, empty: string): string {
	return value.trim() || empty;
}

function listOrEmpty(values: string[], empty: string): string {
	return values.length ? values.join(', ') : empty;
}

function isSiteSummary(summary: OrionWorkflowSummary): summary is OrionSiteSummary {
	return 'site_name' in summary;
}

function isSiteProposal(proposal: OrionWorkflowProposal): proposal is OrionSiteProposal {
	return 'default_seo_title' in proposal;
}

export function createSummaryMessage(
	summary: OrionWorkflowSummary,
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'site' && isSiteSummary(summary)) return createSiteSummaryMessage(summary, labels);

	const lines = [
		labels.summaryIntro,
		'',
		`${labels.summaryProfileKey}: ${valueOrEmpty(summary.suggested_profile_key, labels.summaryEmpty)}`,
		`${labels.summarySiteType}: ${valueOrEmpty(summary.site_type, labels.summaryEmpty)}`,
		`${labels.summaryBusinessType}: ${valueOrEmpty(summary.business_type, labels.summaryEmpty)}`,
		`${labels.summaryWork}: ${valueOrEmpty(summary.work, labels.summaryEmpty)}`,
		`${labels.summaryAudience}: ${valueOrEmpty(summary.audience, labels.summaryEmpty)}`,
		`${labels.summaryTone}: ${listOrEmpty(summary.tone, labels.summaryEmpty)}`,
		'',
		`${labels.summaryTemplates}: ${listOrEmpty(summary.suggested_templates, labels.summaryEmpty)}`,
		`${labels.summaryDefaultPages}: ${listOrEmpty(summary.suggested_default_pages, labels.summaryEmpty)}`,
		`${labels.summaryAssetRoles}: ${listOrEmpty(summary.suggested_asset_roles, labels.summaryEmpty)}`,
		`${labels.summaryCollections}: ${listOrEmpty(summary.suggested_collections, labels.summaryEmpty)}`,
		`${labels.summaryDeferred}: ${listOrEmpty(summary.deferred_to_site_settings, labels.summaryEmpty)}`,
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

function createSiteSummaryMessage(summary: OrionSiteSummary, labels: OrionLabels): OrionMessage {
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

export function createConfirmedMessage(
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	return {
		role: 'assistant',
		text: domain === 'site' ? labels.siteConfirmedReply : labels.confirmedReply,
	};
}

export function createProposalMessage(
	proposal: OrionWorkflowProposal,
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'site' && isSiteProposal(proposal)) return createSiteProposalMessage(proposal, labels);

	const siteProfileProposal = proposal as OrionSiteProfileProposal;
	const pageList = siteProfileProposal.default_pages
		.map((page) => `${page.title} (${page.path}, ${page.template})`)
		.join(', ');

	const lines = [
		labels.proposalIntro,
		'',
		`${labels.proposalProfileKey}: ${valueOrEmpty(siteProfileProposal.profile_key, labels.summaryEmpty)}`,
		`${labels.proposalDescription}: ${valueOrEmpty(siteProfileProposal.description, labels.summaryEmpty)}`,
		`${labels.proposalAssetRoles}: ${listOrEmpty(siteProfileProposal.asset_vocabulary.roles, labels.summaryEmpty)}`,
		`${labels.proposalCollections}: ${listOrEmpty(siteProfileProposal.asset_vocabulary.collections, labels.summaryEmpty)}`,
		`${labels.proposalTemplates}: ${listOrEmpty(siteProfileProposal.enabled_templates, labels.summaryEmpty)}`,
		`${labels.proposalPages}: ${pageList || labels.summaryEmpty}`,
		`${labels.proposalNotes}: ${valueOrEmpty(siteProfileProposal.agent_notes, labels.summaryEmpty)}`,
	];

	return {
		role: 'assistant',
		text: lines.join('\n'),
		actions: [
			{ id: 'apply_proposal', label: labels.applyProposal },
			{ id: 'edit_summary', label: labels.editSummary },
		],
	};
}

function createSiteProposalMessage(proposal: OrionSiteProposal, labels: OrionLabels): OrionMessage {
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

export function createApplySuccessMessage(
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	return {
		role: 'assistant',
		text: domain === 'site' ? labels.siteApplySuccess : labels.applySuccess,
	};
}

export function createEditMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.editReply,
	};
}

export function createSiteTransitionMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: `${labels.siteSettingsStep}: ${labels.siteSettingsTitle}\n\n${labels.siteSettingsTransition}\n\n${labels.siteSettingsPrompt}`,
	};
}
