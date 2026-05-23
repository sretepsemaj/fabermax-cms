import type {
	OrionLabels,
	OrionContactProposal,
	OrionContactSummary,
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

function isContactSummary(summary: OrionWorkflowSummary): summary is OrionContactSummary {
	return 'capabilities' in summary && summary.template === 'contact';
}

function isSiteProposal(proposal: OrionWorkflowProposal): proposal is OrionSiteProposal {
	return 'default_seo_title' in proposal;
}

function isContactProposal(proposal: OrionWorkflowProposal): proposal is OrionContactProposal {
	return 'content' in proposal && proposal.template === 'contact';
}

export function createSummaryMessage(
	summary: OrionWorkflowSummary,
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'site' && isSiteSummary(summary)) return createSiteSummaryMessage(summary, labels);
	if (domain === 'contact_page' && isContactSummary(summary)) return createContactSummaryMessage(summary, labels);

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

function createContactSummaryMessage(summary: OrionContactSummary, labels: OrionLabels): OrionMessage {
	const blockList = summary.capabilities.allowed_blocks
		.map((block) => `${block.type} (${block.purpose})`)
		.join('\n');
	const lines = [
		labels.contactSummaryIntro,
		'',
		`${labels.contactSummaryBlocks}:`,
		blockList || labels.summaryEmpty,
		'',
		`${labels.contactSummaryLayouts}: ${listOrEmpty(summary.capabilities.layout_variants, labels.summaryEmpty)}`,
		`${labels.contactSummaryModelStatus}: ${valueOrEmpty(summary.model_status, labels.summaryEmpty)}`,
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
	if (domain === 'contact_page') {
		return {
			role: 'assistant',
			text: labels.contactConfirmedReply,
		};
	}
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
	if (domain === 'contact_page' && isContactProposal(proposal)) return createContactProposalMessage(proposal, labels);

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

function createContactProposalMessage(proposal: OrionContactProposal, labels: OrionLabels): OrionMessage {
	const content = proposal.content as {
		page_header?: { heading?: unknown; intro?: unknown };
		sections?: unknown;
	};
	const pageHeader = content.page_header || {};
	const sections = Array.isArray(content.sections) ? content.sections : [];
	const sectionList = sections
		.map((section, index) => {
			if (!section || typeof section !== 'object') return `${index + 1}. unknown`;
			const type = 'type' in section ? String(section.type || 'unknown') : 'unknown';
			const layout = 'layout_variant' in section ? String(section.layout_variant || 'center') : 'center';
			return `${index + 1}. ${type} (${layout})`;
		})
		.join('\n');

	const lines = [
		labels.contactProposalIntro,
		'',
		`${labels.contactProposalHeader}: ${valueOrEmpty(String(pageHeader.heading || ''), labels.summaryEmpty)}`,
		`${labels.contactProposalSections}:`,
		sectionList || labels.summaryEmpty,
		'',
		`${labels.contactProposalNotes}: ${valueOrEmpty(proposal.agent_notes, labels.summaryEmpty)}`,
	];

	return {
		role: 'assistant',
		text: lines.join('\n'),
		actions: [
			{ id: 'apply_proposal', label: labels.contactApplyProposal },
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
		text: domain === 'contact_page'
			? labels.contactApplySuccess
			: domain === 'site'
				? labels.siteApplySuccess
				: labels.applySuccess,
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

export function createPagesSeedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: `${labels.pagesStep}: ${labels.pagesTitle}\n\n${labels.pagesPrompt}`,
	};
}
