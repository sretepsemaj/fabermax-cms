import type { OrionWorkflowDomain } from '../../../core/types';
import { siteConfigDomainController } from '../siteConfig/controller';
import { siteProfileDomainController } from '../siteProfile/controller';
import type { DomainControllerAdapter, SupportedWorkflowDomain } from '../shared/types/domainController';

const DOMAIN_CONTROLLERS: Record<SupportedWorkflowDomain, DomainControllerAdapter> = {
	site_profile: siteProfileDomainController,
	site_config: siteConfigDomainController,
};

export function getDomainController(
	domain: OrionWorkflowDomain,
): DomainControllerAdapter | null {
	if (domain === 'admin_home') return null;
	return DOMAIN_CONTROLLERS[domain] ?? null;
}
