import { mergeSiteSummary } from '../../../core/workflow';
import type {
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../core/types';
import type { OrionSiteProposal, OrionSiteSummary } from '../../../core/workflow/siteConfig';
import {
	createSiteConfigApplySuccessMessage,
	createSiteConfigConfirmedMessage,
	createSiteConfigProposalMessage,
	createSiteConfigSummaryMessage,
} from '../../../core/workflow/siteConfig';
import {
	applySiteProposal,
	decideSiteRoute,
	postSiteConfigProposal,
} from '../../api';
import {
	removeMessageByReplaceKey,
	removeMessagesAtPath,
	replaceLastMessageAtPath,
	upsertMessageAtPath,
} from '../messages';
import type { OrionStepController } from './types';
import { isSiteProposal, isSiteSummary } from '../workflowGuards';
import {
	getSiteConfigCard,
	getSiteConfigCardByKey,
} from '../../../core/workflow/siteConfig';

type SiteConfigActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	pathname: string;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
	state: {
		messagesByPath: Record<string, OrionMessage[]>;
		workflowsByPath: Record<string, OrionWorkflowState>;
	};
	pathname: string;
};

type SiteConfigSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteConfigStepController = OrionStepController<OrionSiteSummary, OrionSiteProposal> & {
	createEditMessage: (activeCardKey: string | null | undefined, labels: OrionLabels) => OrionMessage;
	handleAction: (context: SiteConfigActionContext) => Promise<boolean>;
	handleSubmit: (context: SiteConfigSubmitContext) => Promise<boolean>;
};

function currentSiteConfigSummary(workflow: OrionWorkflowState): OrionSiteSummary | null {
	if (isSiteSummary(workflow.summary)) return workflow.summary;
	if (isSiteSummary(workflow.draftSummary)) return workflow.draftSummary;
	return null;
}

function committedDraftWorkflow(workflow: OrionWorkflowState): OrionWorkflowState {
	return {
		...workflow,
		draftSummary: workflow.summary,
		draftProposal: workflow.proposal,
		summary: null,
		proposal: null,
	};
}

function collectingWorkflow(
	workflow: OrionWorkflowState,
	activeCardKey: string,
): OrionWorkflowState {
	return {
		...workflow,
		step: 'collecting',
		activeCardKey,
	};
}

const SWITCH_ACTION_CARD_KEYS: Partial<Record<OrionMessageAction['id'], string>> = {
	switch_to_branding: 'branding',
	switch_to_typography: 'typography',
	switch_to_theme: 'theme',
	switch_to_components: 'components',
	switch_to_seo: 'seo',
};

async function confirmSiteConfigDraft({
	workflow,
	labels,
	setWorkflow,
	appendMessage,
}: {
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
}): Promise<void> {
	if (!isSiteSummary(workflow.summary)) return;
	if (!isSiteProposal(workflow.proposal)) {
		appendMessage(siteConfigStep.createProposalErrorMessage(labels));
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
	appendMessage(siteConfigStep.createConfirmedMessage(labels));
}

async function applyReadySiteConfigProposal({
	workflow,
	labels,
	setWorkflow,
	appendMessage,
}: {
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
}): Promise<boolean> {
	if (!isSiteProposal(workflow.proposal)) return false;

	try {
		setWorkflow({
			...committedDraftWorkflow(workflow),
			step: 'confirmed',
		});
		appendMessage(siteConfigStep.createConfirmedMessage(labels));
	} catch (error) {
		console.error('[orion] site apply failed', error);
		appendMessage(siteConfigStep.createApplyErrorMessage(labels));
	}

	return true;
}

function switchActionForDecision(decision: { offer_navigation?: boolean; target_card_key?: string | null }): OrionMessageAction | null {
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

function appendDecisionAnswer(
	decision: { answer?: string | null; offer_navigation?: boolean; target_card_key?: string | null },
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

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function currentCardDraftForSummary(
	summary: OrionSiteSummary | null,
	cardKey: string | null | undefined,
): Record<string, unknown> | null {
	const card = getSiteConfigCardByKey(cardKey);
	if (!card) return null;
	const draft = card.draftFromSummary(summary);
	return isRecord(draft) ? draft : null;
}

function isCardOwnedApplyCard(cardKey: string | null | undefined): boolean {
	return cardKey === 'branding' || cardKey === 'typography' || cardKey === 'theme' || cardKey === 'components';
}

function cardOwnedApplyReminder(cardKey: string | null | undefined): string {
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

function cardEditPrompt(cardKey: string | null | undefined, labels: OrionLabels): string {
	if (cardKey === 'branding') return 'Tell me what to change in Branding.';
	if (cardKey === 'typography') return 'Tell me what to change in Typography.';
	if (cardKey === 'theme') return 'Tell me what to change in Theme.';
	if (cardKey === 'components') return 'Tell me what to change in Components.';
	return labels.editReply;
}

function cardEntryText(cardKey: string, fallback: string): string {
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
	return fallback;
}

export const siteConfigStep: SiteConfigStepController = {
	domain: 'site_config' as const,

	async summarize(message: string, currentSummary?: OrionSiteSummary | null): Promise<OrionSiteSummary> {
		const activeCard = getSiteConfigCard(
			typeof currentSummary?.model_input?.card_key === 'string'
				? currentSummary.model_input.card_key
				: null,
		);
		const result = await postSiteConfigProposal(message, currentSummary, {
			cardKey: activeCard.cardKey,
			currentCardDraft: currentCardDraftForSummary(currentSummary ?? null, activeCard.cardKey),
		});
		return result.summary;
	},

	merge(existing: OrionWorkflowSummary | null, next: OrionSiteSummary): OrionSiteSummary {
		return mergeSiteSummary(isSiteSummary(existing) ? existing : null, next);
	},

	createSummaryMessage(summary: OrionSiteSummary, labels: OrionLabels): OrionMessage {
		return createSiteConfigSummaryMessage(summary, labels);
	},

	createConfirmedMessage(labels: OrionLabels): OrionMessage {
		return createSiteConfigConfirmedMessage(labels);
	},

	createEditMessage(activeCardKey: string | null | undefined, labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: cardEditPrompt(activeCardKey, labels),
		};
	},

	async propose(summary: OrionSiteSummary): Promise<OrionSiteProposal> {
		const activeCardKey = typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
		const result = await postSiteConfigProposal(summary.admin_message || '', summary, {
			cardKey: activeCardKey,
			currentCardDraft: currentCardDraftForSummary(summary, activeCardKey),
		});
		return result.proposal;
	},

	createProposalMessage(proposal: OrionSiteProposal, labels: OrionLabels): OrionMessage {
		return createSiteConfigProposalMessage(proposal, labels);
	},

	async apply(proposal: OrionSiteProposal): Promise<void> {
		await applySiteProposal(proposal);
	},

	createApplySuccessMessage(labels: OrionLabels): OrionMessage {
		return createSiteConfigApplySuccessMessage(labels);
	},

	createProposalErrorMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.siteProposalError,
		};
	},

	createApplyErrorMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.siteApplyError,
		};
	},

	async handleAction({
		action,
		workflow,
		labels,
		pathname,
		setWorkflow,
		appendMessage,
		state,
	}: SiteConfigActionContext): Promise<boolean> {
		if (workflow.domain !== 'site_config') return false;

		const switchCardKey = SWITCH_ACTION_CARD_KEYS[action];
		if (switchCardKey) {
			const targetCard = getSiteConfigCardByKey(switchCardKey);
			if (!targetCard) return true;

			setWorkflow({
				...workflow,
				step: 'collecting',
				activeCardKey: targetCard.cardKey,
				summary: null,
				proposal: null,
			});

			removeMessagesAtPath(state, pathname, (message) => message.text === targetCard.entryMessage);
			removeMessagesAtPath(
				state,
				pathname,
				(message) =>
					Boolean(message.review) &&
					Boolean(message.actions?.some((messageAction) => messageAction.id === 'edit_summary')),
			);
			removeMessagesAtPath(
				state,
				pathname,
				(message) =>
					Boolean(message.handoff) &&
					Boolean(message.actions?.some((messageAction) => messageAction.id === action)),
			);
			upsertMessageAtPath(state, pathname, {
				role: 'assistant',
				text: cardEntryText(targetCard.cardKey, targetCard.entryMessage),
				replaceKey: 'site-config-card-entry',
			});
			return true;
		}

		if (action === 'confirm_summary') {
			if (isCardOwnedApplyCard(workflow.activeCardKey)) {
				appendMessage({
					role: 'assistant',
					text: cardOwnedApplyReminder(workflow.activeCardKey),
				});
				return true;
			}
			await confirmSiteConfigDraft({ workflow, labels, setWorkflow, appendMessage });
			return true;
		}

		if (action === 'edit_summary') {
			const activeCardKey = workflow.activeCardKey || getSiteConfigCard(null).cardKey;
			setWorkflow(collectingWorkflow(workflow, activeCardKey));
			replaceLastMessageAtPath(
				state,
				pathname,
				(message) =>
					Boolean(message.review) &&
					Boolean(message.actions?.some((messageAction) => messageAction.id === 'edit_summary')),
				siteConfigStep.createEditMessage(activeCardKey, labels),
			);
			return true;
		}

		if (action === 'apply_proposal') {
			await applyReadySiteConfigProposal({ workflow, labels, setWorkflow, appendMessage });
			return true;
		}

		return false;
	},

	async handleSubmit({
		text,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}: SiteConfigSubmitContext): Promise<boolean> {
		if (workflow.domain !== 'site_config') return false;

		try {
			const currentSummary = currentSiteConfigSummary(workflow);
			const activeCard = getSiteConfigCard(workflow.activeCardKey);
			const currentCardDraft = currentCardDraftForSummary(currentSummary, activeCard.cardKey);
			const savedCardValues =
				workflow.step === 'applied'
					? currentCardDraftForSummary(currentSummary, activeCard.cardKey)
					: null;
			const decision = await decideSiteRoute(text, currentSummary, {
				cardKey: activeCard.cardKey,
				currentCardDraft,
				savedCardValues,
			});

			if (decision.mode === 'answer_question' && decision.answer) {
				appendMessage({
					role: 'assistant',
					text: decision.answer,
				});
				return true;
			}

			if (decision.mode === 'switch_card' && decision.target_card_key) {
				const targetCard = getSiteConfigCardByKey(decision.target_card_key);
				if (targetCard) {
					setWorkflow({
						...collectingWorkflow(workflow, targetCard.cardKey),
					});
					appendMessage({
						role: 'assistant',
						text: decision.answer || targetCard.entryMessage,
					});
					return true;
				}
			}

			if (
				(decision.mode === 'redirect_domain' || decision.mode === 'off_topic' || decision.mode === 'save_card')
				&& !decision.should_change_draft
			) {
				if (decision.mode === 'save_card' && isCardOwnedApplyCard(activeCard.cardKey)) {
					appendMessage({
						role: 'assistant',
						text: cardOwnedApplyReminder(activeCard.cardKey),
					});
					return true;
				}

				if (decision.mode === 'save_card' && currentSummary && workflow.proposal) {
					await confirmSiteConfigDraft({ workflow, labels, setWorkflow, appendMessage });
					return true;
				}

				appendMessage({
					role: 'assistant',
					text: decision.answer || labels.editReply,
				});
				return true;
			}

			if (!decision.should_change_draft) {
				appendDecisionAnswer(decision, appendMessage, labels.editReply);
				return true;
			}

			const nextCardKey = decision.card_key || activeCard.cardKey;
			const result = await postSiteConfigProposal(decision.message || text, currentSummary, {
				domainKey: decision.domain_key,
				cardKey: nextCardKey,
				topic: decision.topic,
				proposalTask: decision.proposal_task,
				currentCardDraft,
				workflowId: decision.workflow_id ?? null,
			});
			const mergedSummary = siteConfigStep.merge(currentSummary, result.summary);
			setWorkflow({
				domain: workflow.domain,
				step: 'summary_ready',
				activeCardKey: nextCardKey,
				summary: mergedSummary,
				proposal: result.proposal,
				draftSummary: workflow.draftSummary ?? null,
				draftProposal: workflow.draftProposal ?? null,
			});
			appendMessage(siteConfigStep.createSummaryMessage(mergedSummary, labels));
		} catch (error) {
			console.error('[orion] site proposal failed', error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}

		return true;
	},
};
