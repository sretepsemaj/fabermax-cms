import type {
	OrionLabels,
	OrionMessage,
	OrionPageContext,
	OrionWorkflowDomain,
	OrionWorkflowProposal,
	OrionWorkflowSummary,
} from './types';
import {
	createContactPageApplySuccessMessage,
	createContactPageConfirmedMessage,
	createContactPageProposalMessage,
	createContactPageSummaryMessage,
	type OrionContactProposal,
	type OrionContactSummary,
} from './workflow/contactPage';
import {
	createSiteProfileApplySuccessMessage,
	createSiteProfileConfirmedMessage,
	createSiteProfileProposalMessage,
	createSiteProfileSummaryMessage,
	type OrionSiteProfileProposal,
	type OrionSummary,
} from './workflow/siteProfile';
import {
	createSiteSettingsApplySuccessMessage,
	createSiteSettingsConfirmedMessage,
	createSiteSettingsProposalMessage,
	createSiteSettingsSummaryMessage,
	type OrionSitePatchProposal,
	type OrionSiteProposal,
	type OrionSiteSummary,
} from './workflow/siteSettings';

export function createSeedMessage(context: OrionPageContext): OrionMessage {
	if (context.key === 'admin_home') {
		return {
			role: 'assistant',
			text: context.prompt,
			actions: [
				{
					id: 'start_step_01',
					label: 'Start Step 01',
				},
			],
		};
	}

	return {
		role: 'assistant',
		text: `${context.step}: ${context.title}\n\n${context.prompt}`,
	};
}

function isSiteSummary(summary: OrionWorkflowSummary): summary is OrionSiteSummary {
	return 'site_name' in summary;
}

function isContactSummary(summary: OrionWorkflowSummary): summary is OrionContactSummary {
	return 'capabilities' in summary && summary.template === 'contact';
}

function isSiteProfileSummary(summary: OrionWorkflowSummary): summary is OrionSummary {
	return 'suggested_profile_key' in summary;
}

function isSiteProposal(proposal: OrionWorkflowProposal): proposal is OrionSiteProposal {
	return 'default_seo_title' in proposal;
}

function isSitePatchProposal(proposal: OrionWorkflowProposal): proposal is OrionSitePatchProposal {
	return 'changes' in proposal;
}

function isContactProposal(proposal: OrionWorkflowProposal): proposal is OrionContactProposal {
	return 'content' in proposal && proposal.template === 'contact';
}

function isSiteProfileProposal(proposal: OrionWorkflowProposal): proposal is OrionSiteProfileProposal {
	return 'profile_key' in proposal;
}

export function createSummaryMessage(
	summary: OrionWorkflowSummary,
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'site' && isSiteSummary(summary)) return createSiteSettingsSummaryMessage(summary, labels);
	if (domain === 'contact_page' && isContactSummary(summary)) return createContactPageSummaryMessage(summary, labels);
	if (isSiteProfileSummary(summary)) return createSiteProfileSummaryMessage(summary, labels);
	return {
		role: 'assistant',
		text: labels.summaryError,
	};
}

export function createConfirmedMessage(
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'contact_page') return createContactPageConfirmedMessage(labels);
	if (domain === 'site') return createSiteSettingsConfirmedMessage(labels);
	return createSiteProfileConfirmedMessage(labels);
}

export function createProposalMessage(
	proposal: OrionWorkflowProposal,
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'site' && isSitePatchProposal(proposal)) return createSiteSettingsProposalMessage(proposal, labels);
	if (domain === 'site' && isSiteProposal(proposal)) return createSiteSettingsProposalMessage(proposal, labels);
	if (domain === 'contact_page' && isContactProposal(proposal)) return createContactPageProposalMessage(proposal, labels);
	if (isSiteProfileProposal(proposal)) return createSiteProfileProposalMessage(proposal, labels);
	return {
		role: 'assistant',
		text: labels.proposalError,
	};
}

export function createApplySuccessMessage(
	labels: OrionLabels,
	domain: OrionWorkflowDomain = 'site_profile',
): OrionMessage {
	if (domain === 'contact_page') return createContactPageApplySuccessMessage(labels);
	if (domain === 'site') return createSiteSettingsApplySuccessMessage(labels);
	return createSiteProfileApplySuccessMessage(labels);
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
