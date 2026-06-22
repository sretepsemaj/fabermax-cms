import type {
	OrionLabels,
	OrionMessage,
	OrionWorkflowDomain,
	OrionWorkflowProposal,
	OrionWorkflowSummary,
} from '../../../../core/types';

export type OrionStepController<
	TSummary extends OrionWorkflowSummary = OrionWorkflowSummary,
	TProposal extends OrionWorkflowProposal = OrionWorkflowProposal,
	TSummarizeContext = void,
	TApplyContext = void,
> = {
	domain: OrionWorkflowDomain;
	summarize: TSummarizeContext extends void
		? (message: string) => Promise<TSummary>
		: (message: string, context: TSummarizeContext) => Promise<TSummary>;
	merge: (existing: OrionWorkflowSummary | null, next: TSummary) => TSummary;
	createSummaryMessage: (summary: TSummary, labels: OrionLabels) => OrionMessage;
	createConfirmedMessage: (labels: OrionLabels) => OrionMessage;
	propose: (summary: TSummary) => Promise<TProposal>;
	createProposalMessage: (proposal: TProposal, labels: OrionLabels) => OrionMessage;
	apply: TApplyContext extends void
		? (proposal: TProposal) => Promise<void>
		: (context: TApplyContext, proposal: TProposal) => Promise<void>;
	createApplySuccessMessage: (labels: OrionLabels) => OrionMessage;
	createProposalErrorMessage: (labels: OrionLabels) => OrionMessage;
	createApplyErrorMessage: (labels: OrionLabels) => OrionMessage;
};

export type ContactPageStepContext = {
	pageId: number | null;
	currentContent?: Record<string, unknown> | null;
};

export type ContactPageApplyContext = {
	pageId: number;
};
