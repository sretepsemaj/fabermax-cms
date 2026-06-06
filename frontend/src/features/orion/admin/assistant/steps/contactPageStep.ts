import type {
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../core/types';
import type { OrionContactProposal, OrionContactSummary } from '../../../core/workflow/contactPage';
import {
	createContactPageApplySuccessMessage,
	createContactPageConfirmedMessage,
	createContactPageProposalMessage,
	createContactPageSummaryMessage,
} from '../../../core/workflow/contactPage';
import {
	applyContactPageProposal,
	proposeContactPage,
	summarizeContactPageContext,
} from '../../api';
import type { ContactPageApplyContext, ContactPageStepContext, OrionStepController } from './types';
import { isContactProposal, isContactSummary } from '../workflowGuards';

type ContactPageActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	pageId: number | null;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type ContactPageSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	pageContext: ContactPageStepContext;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type ContactPageStepController = OrionStepController<
	OrionContactSummary,
	OrionContactProposal,
	ContactPageStepContext,
	ContactPageApplyContext
> & {
	createEditMessage: (labels: OrionLabels) => OrionMessage;
	handleAction: (context: ContactPageActionContext) => Promise<boolean>;
	handleSubmit: (context: ContactPageSubmitContext) => Promise<boolean>;
	isSummary(summary: OrionWorkflowSummary | null): summary is OrionContactSummary;
};

export const contactPageStep: ContactPageStepController = {
	domain: 'contact_page' as const,

	async summarize(
		message: string,
		context: ContactPageStepContext,
	): Promise<OrionContactSummary> {
		return await summarizeContactPageContext(message, context);
	},

	merge(_existing: OrionWorkflowSummary | null, next: OrionContactSummary): OrionContactSummary {
		return next;
	},

	createSummaryMessage(summary: OrionContactSummary, labels: OrionLabels): OrionMessage {
		return createContactPageSummaryMessage(summary, labels);
	},

	createConfirmedMessage(labels: OrionLabels): OrionMessage {
		return createContactPageConfirmedMessage(labels);
	},

	createEditMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.editReply,
		};
	},

	async propose(summary: OrionContactSummary): Promise<OrionContactProposal> {
		return await proposeContactPage(summary);
	},

	createProposalMessage(proposal: OrionContactProposal, labels: OrionLabels): OrionMessage {
		return createContactPageProposalMessage(proposal, labels);
	},

	async apply(context: ContactPageApplyContext, proposal: OrionContactProposal): Promise<void> {
		await applyContactPageProposal(context.pageId, proposal);
	},

	createApplySuccessMessage(labels: OrionLabels): OrionMessage {
		return createContactPageApplySuccessMessage(labels);
	},

	createProposalErrorMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.contactProposalError,
		};
	},

	createApplyErrorMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.contactApplyError,
		};
	},

	isSummary(summary: OrionWorkflowSummary | null): summary is OrionContactSummary {
		return isContactSummary(summary);
	},

	async handleAction({
		action,
		workflow,
		labels,
		pageId,
		setWorkflow,
		appendMessage,
	}: ContactPageActionContext): Promise<boolean> {
		if (workflow.domain !== 'contact_page') return false;

		if (action === 'confirm_summary') {
			if (!isContactSummary(workflow.summary)) return true;
			const confirmedWorkflow: OrionWorkflowState = {
				...workflow,
				step: 'confirmed',
			};
			setWorkflow(confirmedWorkflow);
			appendMessage(contactPageStep.createConfirmedMessage(labels));

			try {
				const proposal = await contactPageStep.propose(workflow.summary);
				setWorkflow({
					...confirmedWorkflow,
					step: 'proposal_ready',
					proposal,
				});
				appendMessage(contactPageStep.createProposalMessage(proposal, labels));
			} catch (error) {
				console.error('[orion] contact_page proposal failed', error);
				appendMessage(contactPageStep.createProposalErrorMessage(labels));
			}
			return true;
		}

		if (action === 'edit_summary') {
			setWorkflow({
				...workflow,
				step: 'collecting',
			});
			appendMessage(contactPageStep.createEditMessage(labels));
			return true;
		}

		if (action === 'apply_proposal') {
			if (!isContactProposal(workflow.proposal)) return true;
			if (!pageId) {
				appendMessage(contactPageStep.createApplyErrorMessage(labels));
				return true;
			}
			try {
				await contactPageStep.apply({ pageId }, workflow.proposal);
				setWorkflow({
					...workflow,
					step: 'applied',
				});
				appendMessage(contactPageStep.createApplySuccessMessage(labels));
			} catch (error) {
				console.error('[orion] contact_page apply failed', error);
				appendMessage(contactPageStep.createApplyErrorMessage(labels));
			}
			return true;
		}

		return false;
	},

	async handleSubmit({
		text,
		workflow,
		labels,
		pageContext,
		setWorkflow,
		appendMessage,
	}: ContactPageSubmitContext): Promise<boolean> {
		if (workflow.domain !== 'contact_page') return false;

		try {
			const summary = await contactPageStep.summarize(text, pageContext);
			const mergedSummary = contactPageStep.merge(workflow.summary, summary);
			setWorkflow({
				domain: workflow.domain,
				step: 'summary_ready',
				summary: mergedSummary,
				proposal: null,
			});
			appendMessage(contactPageStep.createSummaryMessage(mergedSummary, labels));
		} catch (error) {
			console.error('[orion] contact_page summary failed', error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}

		return true;
	},
};
