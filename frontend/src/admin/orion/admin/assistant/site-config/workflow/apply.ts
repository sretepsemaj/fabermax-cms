// Confirming a card's draft and applying a ready proposal.
import { getSiteConfigCard, getSiteConfigCardByKey } from '../../../../core/workflow/site-config';
import type { OrionAssistantLabels, OrionMessage, OrionWorkflowState } from '../../../../core/types';
import { isSiteProposal, isSiteSummary } from '../../state/guards';
import { collectingWorkflow, committedDraftWorkflow } from './state';
import { cardEntryText, cardOwnedApplyReminder, cardSuccessText, isCardOwnedApplyCard } from './text';
import type { SiteConfigStepUi } from './types';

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
			text: cardOwnedApplyReminder(activeCard.cardKey, labels),
		});
		return;
	}

	if (nextCard) {
		setWorkflow(collectingWorkflow(committedDraftWorkflow(workflow), nextCard.cardKey));
		appendMessage({
			role: 'assistant',
			text: cardSuccessText(activeCard.cardKey, labels),
		});
		appendMessage({
			role: 'assistant',
			text: cardEntryText(nextCard.cardKey, labels),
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
