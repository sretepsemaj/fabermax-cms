import {
	createApplySuccessMessage,
	createConfirmedMessage,
	createProposalMessage,
	createSummaryMessage,
} from '../../../core/messages';
import { mergeSiteSummary } from '../../../core/workflow';
import type {
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../core/types';
import type { OrionSiteProposal, OrionSiteSummary } from '../../../core/workflow/siteSettings';
import {
	applySiteProposal,
	decideSiteRoute,
	proposeSite,
	summarizeSiteContext,
} from '../../api';
import type { OrionStepController } from './types';
import { isSiteProposal, isSiteSummary } from '../workflowGuards';

type SiteSettingsActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteSettingsSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteSettingsStepController = OrionStepController<OrionSiteSummary, OrionSiteProposal> & {
	createEditMessage: (labels: OrionLabels) => OrionMessage;
	handleAction: (context: SiteSettingsActionContext) => Promise<boolean>;
	handleSubmit: (context: SiteSettingsSubmitContext) => Promise<boolean>;
};

async function confirmSiteSettingsDraft({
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

	const confirmedWorkflow: OrionWorkflowState = {
		...workflow,
		step: 'confirmed',
	};
	setWorkflow(confirmedWorkflow);
	appendMessage(siteSettingsStep.createConfirmedMessage(labels));

	try {
		const proposal = await siteSettingsStep.propose(workflow.summary);
		setWorkflow({
			...confirmedWorkflow,
			step: 'proposal_ready',
			proposal,
		});
		appendMessage(siteSettingsStep.createProposalMessage(proposal, labels));
	} catch (error) {
		console.error('[orion] site proposal failed', error);
		appendMessage(siteSettingsStep.createProposalErrorMessage(labels));
	}
}

export const siteSettingsStep: SiteSettingsStepController = {
	domain: 'site' as const,

	async summarize(message: string, currentSummary?: OrionSiteSummary | null): Promise<OrionSiteSummary> {
		return await summarizeSiteContext(message, currentSummary);
	},

	merge(existing: OrionWorkflowSummary | null, next: OrionSiteSummary): OrionSiteSummary {
		return mergeSiteSummary(isSiteSummary(existing) ? existing : null, next);
	},

	createSummaryMessage(summary: OrionSiteSummary, labels: OrionLabels): OrionMessage {
		return createSummaryMessage(summary, labels, 'site');
	},

	createConfirmedMessage(labels: OrionLabels): OrionMessage {
		return createConfirmedMessage(labels, 'site');
	},

	createEditMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.editReply,
		};
	},

	async propose(summary: OrionSiteSummary): Promise<OrionSiteProposal> {
		return await proposeSite(summary);
	},

	createProposalMessage(proposal: OrionSiteProposal, labels: OrionLabels): OrionMessage {
		return createProposalMessage(proposal, labels, 'site');
	},

	async apply(proposal: OrionSiteProposal): Promise<void> {
		await applySiteProposal(proposal);
	},

	createApplySuccessMessage(labels: OrionLabels): OrionMessage {
		return createApplySuccessMessage(labels, 'site');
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
		setWorkflow,
		appendMessage,
	}: SiteSettingsActionContext): Promise<boolean> {
		if (workflow.domain !== 'site') return false;

		if (action === 'confirm_summary') {
			if (!isSiteSummary(workflow.summary)) return true;
			await confirmSiteSettingsDraft({ workflow, labels, setWorkflow, appendMessage });
			return true;
		}

		if (action === 'edit_summary') {
			setWorkflow({
				...workflow,
				step: 'collecting',
			});
			appendMessage(siteSettingsStep.createEditMessage(labels));
			return true;
		}

		if (action === 'apply_proposal') {
			if (!isSiteProposal(workflow.proposal)) return true;
			try {
				await siteSettingsStep.apply(workflow.proposal);
				setWorkflow({
					...workflow,
					step: 'applied',
				});
				appendMessage(siteSettingsStep.createApplySuccessMessage(labels));
			} catch (error) {
				console.error('[orion] site apply failed', error);
				appendMessage(siteSettingsStep.createApplyErrorMessage(labels));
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
	}: SiteSettingsSubmitContext): Promise<boolean> {
		if (workflow.domain !== 'site') return false;

		try {
			const currentSummary = isSiteSummary(workflow.summary) ? workflow.summary : null;
			const decision = await decideSiteRoute(text, currentSummary);

			if (
				(decision.operation === 'answer_question' || decision.operation === 'redirect_to_step') &&
				decision.answer
			) {
				appendMessage({
					role: 'assistant',
					text: decision.answer,
				});
				return true;
			}

			if (decision.operation === 'confirm_draft' && currentSummary) {
				if (workflow.step === 'proposal_ready' && isSiteProposal(workflow.proposal)) {
					appendMessage({
						role: 'assistant',
						text: `Ready to save. Use the ${labels.siteApplyProposal} button when you want to apply these settings.`,
					});
					return true;
				}
				await confirmSiteSettingsDraft({ workflow, labels, setWorkflow, appendMessage });
				return true;
			}

			if (!decision.should_change_draft) {
				appendMessage({
					role: 'assistant',
					text: decision.answer || labels.editReply,
				});
				return true;
			}

			const summary = await siteSettingsStep.summarize(text, currentSummary);
			const mergedSummary = siteSettingsStep.merge(workflow.summary, summary);
			setWorkflow({
				domain: workflow.domain,
				step: 'summary_ready',
				summary: mergedSummary,
				proposal: null,
			});
			appendMessage(siteSettingsStep.createSummaryMessage(mergedSummary, labels));
		} catch (error) {
			console.error('[orion] site summary failed', error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}

		return true;
	},
};
