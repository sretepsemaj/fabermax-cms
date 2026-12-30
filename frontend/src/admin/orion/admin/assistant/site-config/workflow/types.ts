// The site settings workflow's types, and which action switches to which card.
import type {
	OrionAssistantLabels,
	OrionAssistantState,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
} from '../../../../core/types';
import type { OrionSiteProposal, OrionSiteSummary } from '../../../../core/workflow/site-config';
import type { OrionStepController } from '../../shared/types/step';
import type { OrionSiteConfigLabels } from '../context/labels';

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
