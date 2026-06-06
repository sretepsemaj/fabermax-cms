import type {
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowDomain,
	OrionWorkflowState,
} from '../../core/types';
import { createWorkflowForDomain } from '../../core/workflow';
import { loadContactPageContext, readPageIdFromPathname } from './cmsPageContext';
import { createSiteTransitionMessage } from './messages';
import { contactPageStep } from './steps/contactPageStep';
import { siteConfigStep } from './steps/siteConfigStep';
import { siteProfileStep } from './steps/siteProfileStep';

type WorkflowSetter = (workflow: OrionWorkflowState) => void;
type MessageAppender = (message: OrionMessage) => void;

type DomainActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	pathname: string;
	setWorkflow: WorkflowSetter;
	appendMessage: MessageAppender;
	updateVisibleWorkflowContext: () => void;
};

type DomainSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	pathname: string;
	setWorkflow: WorkflowSetter;
	appendMessage: MessageAppender;
};

type DomainControllerAdapter = {
	handleAction: (context: DomainActionContext) => Promise<boolean>;
	handleSubmit: (context: DomainSubmitContext) => Promise<boolean>;
};

type SupportedWorkflowDomain = Exclude<OrionWorkflowDomain, 'admin_home'>;

const siteProfileController: DomainControllerAdapter = {
	async handleAction({
		action,
		workflow,
		labels,
		pathname,
		setWorkflow,
		appendMessage,
		updateVisibleWorkflowContext,
	}): Promise<boolean> {
		if (workflow.domain !== 'site_profile') return false;
		return await siteProfileStep.handleAction({
			action,
			workflow,
			labels,
			setWorkflow,
			appendMessage,
			onApplied() {
				setWorkflow(createWorkflowForDomain('site_config'));
				appendMessage(createSiteTransitionMessage(labels));
				updateVisibleWorkflowContext();
			},
		});
	},

	async handleSubmit({
		text,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}): Promise<boolean> {
		if (workflow.domain !== 'site_profile') return false;
		return await siteProfileStep.handleSubmit({
			text,
			workflow,
			labels,
			setWorkflow,
			appendMessage,
		});
	},
};

const siteConfigController: DomainControllerAdapter = {
	async handleAction({
		action,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}): Promise<boolean> {
		if (workflow.domain !== 'site_config') return false;
		return await siteConfigStep.handleAction({
			action,
			workflow,
			labels,
			setWorkflow,
			appendMessage,
		});
	},

	async handleSubmit({
		text,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}): Promise<boolean> {
		if (workflow.domain !== 'site_config') return false;
		return await siteConfigStep.handleSubmit({
			text,
			workflow,
			labels,
			setWorkflow,
			appendMessage,
		});
	},
};

const contactPageController: DomainControllerAdapter = {
	async handleAction({
		action,
		workflow,
		labels,
		pathname,
		setWorkflow,
		appendMessage,
	}): Promise<boolean> {
		if (workflow.domain !== 'contact_page') return false;
		return await contactPageStep.handleAction({
			action,
			workflow,
			labels,
			pageId: readPageIdFromPathname(pathname),
			setWorkflow,
			appendMessage,
		});
	},

	async handleSubmit({
		text,
		workflow,
		labels,
		pathname,
		setWorkflow,
		appendMessage,
	}): Promise<boolean> {
		if (workflow.domain !== 'contact_page') return false;
		return await contactPageStep.handleSubmit({
			text,
			workflow,
			labels,
			pageContext: await loadContactPageContext(pathname),
			setWorkflow,
			appendMessage,
		});
	},
};

const DOMAIN_CONTROLLERS: Record<SupportedWorkflowDomain, DomainControllerAdapter> = {
	site_profile: siteProfileController,
	site_config: siteConfigController,
	contact_page: contactPageController,
};

export function getDomainController(
	domain: OrionWorkflowDomain,
): DomainControllerAdapter | null {
	if (domain === 'admin_home') return null;
	return DOMAIN_CONTROLLERS[domain];
}
