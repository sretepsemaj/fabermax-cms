import type { SiteProfileActionContext, SiteProfileStepUi } from './workflow';
import {
	collectingWorkflow,
	confirmSiteProfileDraft,
	editSiteProfileCardKeyFromAction,
	getSiteProfileCard,
	getSiteProfileCardByKey,
	getSiteProfileCardForSummary,
	isSiteProfileProposal,
	isSiteProfileSummary,
	SITE_PROFILE_SITE_TYPE_CARD_KEY,
} from './workflow';

export async function handleSiteProfileAction(
	ui: SiteProfileStepUi,
	{
		action,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
		onApplied,
	}: SiteProfileActionContext,
): Promise<boolean> {
	if (workflow.domain !== 'site_profile') return false;

	if (action === 'confirm_summary') {
		await confirmSiteProfileDraft(ui, { workflow, labels, setWorkflow, appendMessage });
		return true;
	}

	if (action === 'edit_summary') {
		const currentSummary = isSiteProfileSummary(workflow.summary) ? workflow.summary : null;
		const currentCard = currentSummary
			? getSiteProfileCardForSummary(currentSummary)
			: getSiteProfileCard(workflow.activeCardKey || SITE_PROFILE_SITE_TYPE_CARD_KEY);

		setWorkflow(collectingWorkflow(workflow, currentCard.cardKey, false));
		appendMessage(ui.createEditMessage(labels));
		return true;
	}

	const targetCardKey = editSiteProfileCardKeyFromAction(action);
	if (targetCardKey) {
		const targetCard = getSiteProfileCardByKey(targetCardKey);
		if (!targetCard) return true;
		setWorkflow(collectingWorkflow(workflow, targetCard.cardKey, true));
		appendMessage(ui.createEditMessage(labels));
		return true;
	}

	if (action === 'apply_proposal') {
		if (!isSiteProfileProposal(workflow.proposal)) return true;
		try {
			await ui.apply(workflow.proposal);
			setWorkflow({
				...workflow,
				step: 'applied',
			});
			appendMessage(ui.createApplySuccessMessage(labels));
			onApplied?.();
		} catch (error) {
			console.error('[orion] site_profile apply failed', error);
			appendMessage(ui.createApplyErrorMessage(labels));
		}
		return true;
	}

	return false;
}
