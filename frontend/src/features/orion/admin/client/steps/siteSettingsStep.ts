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
	OrionSiteProposal,
	OrionSiteSummary,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../core/types';
import {
	applySiteProposal,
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

export const siteSettingsStep: SiteSettingsStepController = {
	domain: 'site' as const,

	async summarize(message: string): Promise<OrionSiteSummary> {
		return await summarizeSiteContext(message);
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
			if (/\b(search description|seo description|meta description)\b/i.test(text)) {
				appendMessage({
					role: 'assistant',
					text: labels.siteSeoDescriptionHelp,
				});
			}
			const summary = await siteSettingsStep.summarize(text);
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
