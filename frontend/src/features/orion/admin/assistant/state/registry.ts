import type {
	OrionLabels,
	OrionMessage,
	OrionWorkflowDomain,
	OrionWorkflowState,
} from '../../../core/types';
import { siteConfigDomainController } from '../siteConfig/controller';
import { siteProfileDomainController } from '../siteProfile/controller';
import type {
	DomainActionContext,
	DomainControllerAdapter,
	DomainSubmitContext,
	MessageAppender,
	SupportedWorkflowDomain,
	WorkflowSetter,
} from '../shared/types/domainController';
import { loadContactPageContext, readPageIdFromPathname } from '../context/contactPage';
import { contactPageStep } from '../steps/contactPageStep';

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
	site_profile: siteProfileDomainController,
	site_config: siteConfigDomainController,
	contact_page: contactPageController,
};

export function getDomainController(
	domain: OrionWorkflowDomain,
): DomainControllerAdapter | null {
	if (domain === 'admin_home') return null;
	return DOMAIN_CONTROLLERS[domain];
}
