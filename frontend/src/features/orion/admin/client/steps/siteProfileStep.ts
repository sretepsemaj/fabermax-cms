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
import type { OrionSiteProfileProposal, OrionSummary } from '../../../core/workflow/siteProfile';
import {
	applySiteProfileProposal,
	proposeSiteProfile,
	summarizeSiteProfileContext,
} from '../../api';
import type { OrionStepController } from './types';
import { isSiteProfileProposal, isSiteProfileSummary } from '../workflowGuards';

type SiteProfileActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
	onApplied?: () => void;
};

type SiteProfileSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteProfileStepController = OrionStepController<OrionSummary, OrionSiteProfileProposal> & {
	createEditMessage: (labels: OrionLabels) => OrionMessage;
	handleAction: (context: SiteProfileActionContext) => Promise<boolean>;
	handleSubmit: (context: SiteProfileSubmitContext) => Promise<boolean>;
};

export const siteProfileStep: SiteProfileStepController = {
	domain: 'site_profile' as const,

	async summarize(message: string): Promise<OrionSummary> {
		return await summarizeSiteProfileContext(message);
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
		return await proposeSiteProfile(summary);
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
			if (!isSiteProfileSummary(workflow.summary)) return true;
			const confirmedWorkflow: OrionWorkflowState = {
				...workflow,
				step: 'confirmed',
			};
			setWorkflow(confirmedWorkflow);
			appendMessage(siteProfileStep.createConfirmedMessage(labels));

			try {
				const proposal = await siteProfileStep.propose(workflow.summary);
				setWorkflow({
					...confirmedWorkflow,
					step: 'proposal_ready',
					proposal,
				});
				appendMessage(siteProfileStep.createProposalMessage(proposal, labels));
			} catch (error) {
				console.error('[orion] site_profile proposal failed', error);
				appendMessage(siteProfileStep.createProposalErrorMessage(labels));
			}
			return true;
		}

		if (action === 'edit_summary') {
			setWorkflow({
				...workflow,
				step: 'collecting',
			});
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
			const summary = await siteProfileStep.summarize(text);
			const mergedSummary = siteProfileStep.merge(workflow.summary, summary);
			setWorkflow({
				domain: workflow.domain,
				step: 'summary_ready',
				summary: mergedSummary,
				proposal: null,
			});
			appendMessage(siteProfileStep.createSummaryMessage(mergedSummary, labels));
		} catch (error) {
			console.error('[orion] site_profile summary failed', error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}

		return true;
	},
};
