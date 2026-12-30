import { adminHomeDomainController } from '../admin-home/controller';
import type { OrionWorkflowDomain } from '../../../core/types';
import { headerNavDomainController } from '../header-nav/controller';
import { siteConfigDomainController } from '../site-config/controller';
import { siteProfileDomainController } from '../site-profile/controller';
import type { DomainControllerAdapter, SupportedWorkflowDomain } from '../shared/types/domainController';

const DOMAIN_CONTROLLERS: Record<SupportedWorkflowDomain, DomainControllerAdapter> = {
	admin_home: adminHomeDomainController,
	site_profile: siteProfileDomainController,
	site_config: siteConfigDomainController,
	header_nav: headerNavDomainController,
};

export function getDomainController(
	domain: OrionWorkflowDomain,
): DomainControllerAdapter | null {
	return DOMAIN_CONTROLLERS[domain] ?? null;
}
