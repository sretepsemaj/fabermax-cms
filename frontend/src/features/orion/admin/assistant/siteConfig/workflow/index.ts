import {
	createSiteConfigApplySuccessMessage,
	createSiteConfigConfirmedMessage,
	createSiteConfigProposalMessage,
	createSiteConfigSummaryMessage,
	getSiteConfigCard,
	getSiteConfigCardByKey,
	mergeSiteSummary,
} from '../../../../core/workflow/siteConfig';
import type {
	OrionAssistantLabels,
	OrionAssistantState,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../../core/types';
import type {
	OrionSiteProposal,
	OrionSiteSummary,
} from '../../../../core/workflow/siteConfig';
import type { OrionStepController } from '../../shared/types/step';
import type { OrionSiteConfigLabels } from '../context/labels';
import { isSiteProposal, isSiteSummary } from '../../state/guards';

export type SiteConfigAssistantState = Pick<
	OrionAssistantState,
	'messagesByPath' | 'workflowsByPath'
>;

export type SiteConfigActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionAssistantLabels;
	pathname: string;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
	state: SiteConfigAssistantState;
};

export type SiteConfigSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionAssistantLabels;
	pathname: string;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

export type SiteConfigStepController = OrionStepController<
	OrionSiteSummary,
	OrionSiteProposal,
	SiteConfigSummarizeContext
> & {
	createEditMessage: (
		activeCardKey: string | null | undefined,
		labels: OrionSiteConfigLabels,
	) => OrionMessage;
	handleAction: (context: SiteConfigActionContext) => Promise<boolean>;
	handleSubmit: (context: SiteConfigSubmitContext) => Promise<boolean>;
};

export type SiteConfigSummarizeContext = {
	currentSummary?: OrionSiteSummary | null;
	cardKey?: string | null;
	currentCardDraft?: Record<string, unknown> | null;
};

export type SiteConfigStepUi = Pick<
	SiteConfigStepController,
	| 'createSummaryMessage'
	| 'createConfirmedMessage'
	| 'createEditMessage'
	| 'createProposalMessage'
	| 'createApplySuccessMessage'
	| 'createProposalErrorMessage'
	| 'createApplyErrorMessage'
	| 'merge'
	| 'apply'
>;

export const SWITCH_ACTION_CARD_KEYS: Partial<
	Record<OrionMessageAction['id'], string>
> = {
	switch_to_branding: 'branding',
	switch_to_typography: 'typography',
	switch_to_theme: 'theme',
	switch_to_components: 'components',
	switch_to_seo: 'seo',
};

export function currentSiteConfigSummary(
	workflow: OrionWorkflowState,
): OrionSiteSummary | null {
	if (isSiteSummary(workflow.summary)) return workflow.summary;
	const draftSummary = workflow.draftSummary ?? null;
	if (isSiteSummary(draftSummary)) return draftSummary;
	return null;
}

export function committedDraftWorkflow(
	workflow: OrionWorkflowState,
): OrionWorkflowState {
	return {
		...workflow,
		draftSummary: workflow.summary,
		draftProposal: workflow.proposal,
		summary: null,
		proposal: null,
	};
}

export function collectingWorkflow(
	workflow: OrionWorkflowState,
	activeCardKey: string,
): OrionWorkflowState {
	return {
		...workflow,
		step: 'collecting',
		activeCardKey,
	};
}

export function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export function currentCardDraftForSummary(
	summary: OrionSiteSummary | null,
	cardKey: string | null | undefined,
): Record<string, unknown> | null {
	const card = getSiteConfigCardByKey(cardKey);
	if (!card) return null;
	const draft = card.draftFromSummary(summary);
	return isRecord(draft) ? draft : null;
}

export function isCardOwnedApplyCard(
	cardKey: string | null | undefined,
): boolean {
	return (
		cardKey === 'branding' ||
		cardKey === 'typography' ||
		cardKey === 'theme' ||
		cardKey === 'components' ||
		cardKey === 'seo'
	);
}

export function cardOwnedApplyReminder(
	cardKey: string | null | undefined,
): string {
	if (cardKey === 'seo') {
		return 'Review the SEO area in the admin page, then use SAVE SETTINGS to continue.';
	}
	if (cardKey === 'components') {
		return 'Review the Components card in the admin page, then click APPLY to continue.';
	}
	if (cardKey === 'theme') {
		return 'Review the Theme card in the admin page, then click APPLY to continue.';
	}
	if (cardKey === 'typography') {
		return 'Review the Typography card in the admin page, then click APPLY to continue.';
	}
	return 'Review the Branding card in the admin page, then click APPLY to continue.';
}

function cardEditPrompt(
	cardKey: string | null | undefined,
	labels: OrionSiteConfigLabels,
): string {
	if (cardKey === 'branding') return 'Tell me what to change in Branding.';
	if (cardKey === 'typography') return 'Tell me what to change in Typography.';
	if (cardKey === 'theme') return 'Tell me what to change in Theme.';
	if (cardKey === 'components') return 'Tell me what to change in Components.';
	if (cardKey === 'seo') return 'Tell me what to change in SEO.';
	return labels.editReply;
}

export function cardEntryText(cardKey: string, fallback: string): string {
	if (cardKey === 'branding') {
		return 'We’re back on Branding. What would you like me to change?';
	}
	if (cardKey === 'typography') {
		return 'We’re back on Typography. What would you like me to change?';
	}
	if (cardKey === 'theme') {
		return 'We’re back on Theme. What would you like me to change?';
	}
	if (cardKey === 'components') {
		return 'We’re back on Components. What would you like me to change?';
	}
	if (cardKey === 'seo') {
		return 'We’re back on SEO. What would you like me to change?';
	}
	return fallback;
}

export async function confirmSiteConfigDraft(
	ui: Pick<
		SiteConfigStepUi,
		'createProposalErrorMessage' | 'createConfirmedMessage'
	>,
	{
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}: {
		workflow: OrionWorkflowState;
		labels: OrionAssistantLabels;
		setWorkflow: (workflow: OrionWorkflowState) => void;
		appendMessage: (message: OrionMessage) => void;
	},
): Promise<void> {
	if (!isSiteSummary(workflow.summary)) return;
	if (!isSiteProposal(workflow.proposal)) {
		appendMessage(ui.createProposalErrorMessage(labels));
		return;
	}

	const activeCard = getSiteConfigCard(workflow.activeCardKey);
	const nextCard = getSiteConfigCardByKey(activeCard.nextCardKey);

	if (isCardOwnedApplyCard(activeCard.cardKey)) {
		appendMessage({
			role: 'assistant',
			text: cardOwnedApplyReminder(activeCard.cardKey),
		});
		return;
	}

	if (nextCard) {
		setWorkflow(collectingWorkflow(committedDraftWorkflow(workflow), nextCard.cardKey));
		appendMessage({
			role: 'assistant',
			text: activeCard.successMessage,
		});
		appendMessage({
			role: 'assistant',
			text: nextCard.entryMessage,
		});
		return;
	}

	setWorkflow({
		...committedDraftWorkflow(workflow),
		step: 'confirmed',
	});
	appendMessage(ui.createConfirmedMessage(labels));
}

export async function applyReadySiteConfigProposal(
	ui: Pick<
		SiteConfigStepUi,
		'createConfirmedMessage' | 'createApplyErrorMessage'
	>,
	{
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}: {
		workflow: OrionWorkflowState;
		labels: OrionAssistantLabels;
		setWorkflow: (workflow: OrionWorkflowState) => void;
		appendMessage: (message: OrionMessage) => void;
	},
): Promise<boolean> {
	if (!isSiteProposal(workflow.proposal)) return false;

	try {
		setWorkflow({
			...committedDraftWorkflow(workflow),
			step: 'confirmed',
		});
		appendMessage(ui.createConfirmedMessage(labels));
	} catch (error) {
		console.error('[orion] site apply failed', error);
		appendMessage(ui.createApplyErrorMessage(labels));
	}

	return true;
}

function switchActionForDecision(decision: {
	offer_navigation?: boolean;
	target_card_key?: string | null;
}): OrionMessageAction | null {
	if (!decision.offer_navigation) return null;
	const targetCard = getSiteConfigCardByKey(decision.target_card_key);
	if (!targetCard) return null;

	const actionId = `switch_to_${targetCard.cardKey}` as OrionMessageAction['id'];
	if (!SWITCH_ACTION_CARD_KEYS[actionId]) return null;

	return {
		id: actionId,
		label: `Switch to ${targetCard.title}`,
	};
}

export function appendDecisionAnswer(
	decision: {
		answer?: string | null;
		offer_navigation?: boolean;
		target_card_key?: string | null;
	},
	appendMessage: (message: OrionMessage) => void,
	fallbackText: string,
): void {
	const switchAction = switchActionForDecision(decision);
	appendMessage({
		role: 'assistant',
		text: decision.answer || fallbackText,
		actions: switchAction ? [switchAction] : undefined,
	});
}

export function createSiteConfigEditMessage(
	activeCardKey: string | null | undefined,
	labels: OrionSiteConfigLabels,
): OrionMessage {
	return {
		role: 'assistant',
		text: cardEditPrompt(activeCardKey, labels),
	};
}

export {
	createSiteConfigApplySuccessMessage,
	createSiteConfigConfirmedMessage,
	createSiteConfigProposalMessage,
	createSiteConfigSummaryMessage,
	getSiteConfigCard,
	getSiteConfigCardByKey,
	isSiteProposal,
	isSiteSummary,
	mergeSiteSummary,
};
