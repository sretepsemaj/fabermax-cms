import type { OrionLabels, OrionMessage, OrionPageContext, OrionSummary } from './types';

export function createSeedMessage(context: OrionPageContext): OrionMessage {
	return {
		role: 'assistant',
		text: `${context.step}: ${context.title}\n\n${context.prompt}`,
	};
}

export function createPlaceholderReply(
	text: string,
	context: OrionPageContext,
	labels: OrionLabels,
): string {
	const trimmed = text.trim();
	if (trimmed.length < 40) return labels.shortReply;

	return labels.heldReply.replaceAll('{title}', context.title);
}

function valueOrEmpty(value: string, empty: string): string {
	return value.trim() || empty;
}

export function createSummaryMessage(summary: OrionSummary, labels: OrionLabels): OrionMessage {
	const lines = [
		labels.summaryIntro,
		'',
		`${labels.summarySiteType}: ${valueOrEmpty(summary.site_type, labels.summaryEmpty)}`,
		`${labels.summaryWork}: ${valueOrEmpty(summary.work, labels.summaryEmpty)}`,
		`${labels.summaryAudience}: ${valueOrEmpty(summary.audience, labels.summaryEmpty)}`,
		`${labels.summaryTone}: ${valueOrEmpty(summary.tone, labels.summaryEmpty)}`,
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

export function createConfirmedMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.confirmedReply,
	};
}

export function createEditMessage(labels: OrionLabels): OrionMessage {
	return {
		role: 'assistant',
		text: labels.editReply,
	};
}
