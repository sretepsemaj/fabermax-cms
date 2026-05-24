import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionSiteProfileProposal, OrionSummary } from './types';
import { createSiteProfileReviewCard } from './review';

function valueOrEmpty(value: string, empty: string): string {
	return value.trim() || empty;
}

function listOrEmpty(values: string[], empty: string): string {
	return values.length ? values.join(', ') : empty;
}

export function createSiteProfileSummaryMessage(
	summary: OrionSummary,
	labels: OrionLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: labels.summaryIntro,
		review: createSiteProfileReviewCard(summary, labels),
		actions: [
			{ id: 'confirm_summary', label: labels.confirmSummary },
			{ id: 'edit_summary', label: labels.editSummary },
		],
	};
}

export function createSiteProfileConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.confirmedReply,
	};
}

export function createSiteProfileEditMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.editReply,
	};
}

export function createSiteProfileProposalMessage(
	proposal: OrionSiteProfileProposal,
	labels: OrionLabels,
): OrionMessage {
	const pageList = proposal.default_pages
		.map((page) => `${page.title} (${page.path}, ${page.template})`)
		.join(', ');

	const lines = [
		labels.proposalIntro,
		'',
		`${labels.proposalProfileKey}: ${valueOrEmpty(proposal.profile_key, labels.summaryEmpty)}`,
		`${labels.proposalDescription}: ${valueOrEmpty(proposal.description, labels.summaryEmpty)}`,
		`${labels.proposalAssetRoles}: ${listOrEmpty(proposal.asset_vocabulary.roles, labels.summaryEmpty)}`,
		`${labels.proposalCollections}: ${listOrEmpty(proposal.asset_vocabulary.collections, labels.summaryEmpty)}`,
		`${labels.proposalTemplates}: ${listOrEmpty(proposal.enabled_templates, labels.summaryEmpty)}`,
		`${labels.proposalPages}: ${pageList || labels.summaryEmpty}`,
		`${labels.proposalNotes}: ${valueOrEmpty(proposal.agent_notes, labels.summaryEmpty)}`,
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

export function createSiteProfileApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applySuccess,
	};
}

export function createSiteProfileProposalErrorMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.proposalError,
	};
}

export function createSiteProfileApplyErrorMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.applyError,
	};
}
