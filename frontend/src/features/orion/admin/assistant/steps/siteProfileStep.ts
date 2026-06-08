import {
	createSiteProfileApplyErrorMessage,
	createSiteProfileApplySuccessMessage,
	createSiteProfileConfirmedMessage,
	createSiteProfileEditMessage,
	createSiteProfileProposalErrorMessage,
	createSiteProfileProposalMessage,
	createSiteProfileSummaryMessage,
} from '../../../core/workflow/siteProfile';
import { mergeSiteProfileSummary } from '../../../core/workflow/siteProfile';
import type {
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../core/types';
import type {
	OrionSiteProfileProposal,
	OrionSummary,
} from '../../../core/workflow/siteProfile';
import {
	applySiteProfileProposal,
	decideSiteProfileRoute,
	postSiteProfileProposal,
} from '../../api';
import type { OrionStepController } from './types';
import { isSiteProfileProposal, isSiteProfileSummary } from '../workflowGuards';
import {
	getSiteProfileCard,
	getSiteProfileCardByKey,
	getSiteProfileCardForSummary,
} from '../../../core/workflow/siteProfile';
import { SITE_PROFILE_SITE_TYPE_CARD_KEY } from '../../../core/workflow/siteProfile/cards/types';

type SiteProfileActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
	onApplied?: () => void;
};

type SiteProfileSummarizeContext = {
	currentSummary?: OrionSummary | null;
	cardKey?: string | null;
	currentCardDraft?: Record<string, unknown> | null;
};

type SiteProfileSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteProfileStepController = OrionStepController<
	OrionSummary,
	OrionSiteProfileProposal,
	SiteProfileSummarizeContext
> & {
	createEditMessage: (labels: OrionLabels) => OrionMessage;
	handleAction: (context: SiteProfileActionContext) => Promise<boolean>;
	handleSubmit: (context: SiteProfileSubmitContext) => Promise<boolean>;
};

function proposalReadyWorkflow(workflow: OrionWorkflowState): OrionWorkflowState {
	return {
		...workflow,
		step: 'proposal_ready',
		returnToFinalReview: false,
	};
}

function collectingWorkflow(
	workflow: OrionWorkflowState,
	activeCardKey: string,
	returnToFinalReview: boolean,
): OrionWorkflowState {
	return {
		...workflow,
		step: 'collecting',
		activeCardKey,
		returnToFinalReview,
	};
}

function editSiteProfileCardKeyFromAction(
	action: OrionMessageAction['id'],
): 'site_type' | 'starter_pages' | 'media' | null {
	if (action === 'edit_site_profile_site_type') return 'site_type';
	if (action === 'edit_site_profile_starter_pages') return 'starter_pages';
	if (action === 'edit_site_profile_media') return 'media';
	return null;
}

async function confirmSiteProfileDraft({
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
	if (!isSiteProfileSummary(workflow.summary)) return;
	if (!isSiteProfileProposal(workflow.proposal)) {
		appendMessage(siteProfileStep.createProposalErrorMessage(labels));
		return;
	}

	const activeCard = getSiteProfileCard(workflow.activeCardKey || SITE_PROFILE_SITE_TYPE_CARD_KEY);
	const nextCard = getSiteProfileCardByKey(activeCard.nextCardKey);

	if (workflow.returnToFinalReview) {
		setWorkflow(proposalReadyWorkflow(workflow));
		appendMessage(siteProfileStep.createProposalMessage(workflow.proposal, labels));
		return;
	}

	if (nextCard) {
		setWorkflow(collectingWorkflow(workflow, nextCard.cardKey, false));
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

	setWorkflow(proposalReadyWorkflow(workflow));
	appendMessage(siteProfileStep.createConfirmedMessage(labels));
	appendMessage(siteProfileStep.createProposalMessage(workflow.proposal, labels));
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function currentCardDraftForSummary(
	summary: OrionSummary | null,
	cardKey: string | null | undefined,
): Record<string, unknown> | null {
	const card = getSiteProfileCardByKey(cardKey);
	if (!card) return null;
	const draft = card.draftFromSummary(summary);
	return isRecord(draft) ? draft : null;
}

export const siteProfileStep: SiteProfileStepController = {
	domain: 'site_profile' as const,

	async summarize(message: string, context: SiteProfileSummarizeContext = {}): Promise<OrionSummary> {
		const result = await postSiteProfileProposal(
			message,
			context.currentSummary,
			{
				cardKey: context.cardKey,
				currentCardDraft: context.currentCardDraft,
			},
		);
		return result.summary;
	},

	merge(existing: OrionWorkflowSummary | null, next: OrionSummary): OrionSummary {
		return mergeSiteProfileSummary(isSiteProfileSummary(existing) ? existing : null, next);
	},

	createSummaryMessage(summary: OrionSummary, labels: OrionLabels): OrionMessage {
		return createSiteProfileSummaryMessage(summary, labels);
	},

	createConfirmedMessage(labels: OrionLabels): OrionMessage {
		return createSiteProfileConfirmedMessage(labels);
	},

	createEditMessage(labels: OrionLabels): OrionMessage {
		return createSiteProfileEditMessage(labels);
	},

	async propose(summary: OrionSummary): Promise<OrionSiteProfileProposal> {
		const activeCardKey = typeof summary.model_input?.card_key === 'string' ? summary.model_input.card_key : null;
		const result = await postSiteProfileProposal(summary.admin_message || '', summary, {
			cardKey: activeCardKey,
			currentCardDraft: currentCardDraftForSummary(summary, activeCardKey),
		});
		return result.proposal;
	},

	createProposalMessage(proposal: OrionSiteProfileProposal, labels: OrionLabels): OrionMessage {
		return createSiteProfileProposalMessage(proposal, labels);
	},

	async apply(proposal: OrionSiteProfileProposal): Promise<void> {
		await applySiteProfileProposal(proposal);
	},

	createApplySuccessMessage(labels: OrionLabels): OrionMessage {
		return createSiteProfileApplySuccessMessage(labels);
	},

	createProposalErrorMessage(labels: OrionLabels): OrionMessage {
		return createSiteProfileProposalErrorMessage(labels);
	},

	createApplyErrorMessage(labels: OrionLabels): OrionMessage {
		return createSiteProfileApplyErrorMessage(labels);
	},

	async handleAction({
		action,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
		onApplied,
	}: SiteProfileActionContext): Promise<boolean> {
		if (workflow.domain !== 'site_profile') return false;

		if (action === 'confirm_summary') {
			await confirmSiteProfileDraft({ workflow, labels, setWorkflow, appendMessage });
			return true;
		}

		if (action === 'edit_summary') {
			const currentSummary = isSiteProfileSummary(workflow.summary) ? workflow.summary : null;
			const currentCard = currentSummary
				? getSiteProfileCardForSummary(currentSummary)
				: getSiteProfileCard(workflow.activeCardKey || SITE_PROFILE_SITE_TYPE_CARD_KEY);

			setWorkflow(collectingWorkflow(workflow, currentCard.cardKey, false));
			appendMessage(siteProfileStep.createEditMessage(labels));
			return true;
		}

		const targetCardKey = editSiteProfileCardKeyFromAction(action);
		if (targetCardKey) {
			const targetCard = getSiteProfileCardByKey(targetCardKey);
			if (!targetCard) return true;
			setWorkflow(collectingWorkflow(workflow, targetCard.cardKey, true));
			appendMessage(siteProfileStep.createEditMessage(labels));
			return true;
		}

		if (action === 'apply_proposal') {
			if (!isSiteProfileProposal(workflow.proposal)) return true;
			try {
				await siteProfileStep.apply(workflow.proposal);
				setWorkflow({
					...workflow,
					step: 'applied',
				});
				appendMessage(siteProfileStep.createApplySuccessMessage(labels));
				onApplied?.();
			} catch (error) {
				console.error('[orion] site_profile apply failed', error);
				appendMessage(siteProfileStep.createApplyErrorMessage(labels));
			}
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
	}: SiteProfileSubmitContext): Promise<boolean> {
		if (workflow.domain !== 'site_profile') return false;

		try {
			const currentSummary = isSiteProfileSummary(workflow.summary) ? workflow.summary : null;
			const activeCard = getSiteProfileCard(workflow.activeCardKey);
			const currentCardDraft = currentCardDraftForSummary(currentSummary, activeCard.cardKey);

			const decision = await decideSiteProfileRoute(
				text,
				currentSummary,
				{
					cardKey: activeCard.cardKey,
					currentCardDraft,
				},
			);

			if (decision.mode === 'answer_question' && decision.answer) {
				appendMessage({
					role: 'assistant',
					text: decision.answer,
				});
				return true;
			}

			if (decision.mode === 'switch_card' && decision.target_card_key) {
				const targetCard = getSiteProfileCardByKey(decision.target_card_key);
				if (targetCard) {
					setWorkflow({
						...workflow,
						activeCardKey: targetCard.cardKey,
					});
					appendMessage({
						role: 'assistant',
						text: decision.answer || targetCard.entryMessage,
					});
					return true;
				}
			}

			if ((decision.mode === 'redirect_domain' || decision.mode === 'off_topic' || decision.mode === 'save_card') && !decision.should_change_draft) {
				if (decision.mode === 'save_card' && currentSummary && workflow.proposal) {
					await confirmSiteProfileDraft({ workflow, labels, setWorkflow, appendMessage });
					return true;
				}

				appendMessage({
					role: 'assistant',
					text: decision.answer || labels.editReply,
				});
				return true;
			}

			if (!decision.should_change_draft) {
				appendMessage({
					role: 'assistant',
					text: decision.answer || labels.editReply,
				});
				return true;
			}

			const result = await postSiteProfileProposal(
				text,
				currentSummary,
				{
					cardKey: decision.card_key || activeCard.cardKey,
					currentCardDraft,
				},
			);
			const mergedSummary = siteProfileStep.merge(workflow.summary, result.summary);
			setWorkflow({
				domain: workflow.domain,
				step: 'summary_ready',
				activeCardKey: decision.card_key || activeCard.cardKey,
				returnToFinalReview: workflow.returnToFinalReview ?? false,
				summary: mergedSummary,
				proposal: result.proposal,
			});
			appendMessage(siteProfileStep.createSummaryMessage(mergedSummary, labels));
		} catch (error) {
			console.error('[orion] site_profile proposal failed', error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}

		return true;
	},
};
