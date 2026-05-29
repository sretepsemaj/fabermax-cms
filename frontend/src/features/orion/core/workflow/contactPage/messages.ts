import type { OrionLabels, OrionMessage } from '../../types';
import type { OrionContactProposal, OrionContactSummary } from './types';

function valueOrEmpty(value: string, empty: string): string {
	return value.trim() || empty;
}

function listOrEmpty(values: string[], empty: string): string {
	return values.length ? values.join(', ') : empty;
}

export function createContactPageSummaryMessage(
	summary: OrionContactSummary,
	labels: OrionLabels,
): OrionMessage {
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

export function createContactPageConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.contactConfirmedReply,
	};
}

export function createContactPageProposalMessage(
	proposal: OrionContactProposal,
	labels: OrionLabels,
): OrionMessage {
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

export function createContactPageApplySuccessMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.contactApplySuccess,
	};
}
