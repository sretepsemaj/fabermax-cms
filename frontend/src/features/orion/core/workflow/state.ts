import type { OrionWorkflowDomain, OrionWorkflowState } from '../types';
import { SITE_PROFILE_SITE_TYPE_CARD_KEY } from './siteProfile/cards/types';
import { SITE_CONFIG_BRANDING_CARD_KEY } from './siteConfig/cards/types';

export function defaultWorkflowState(): OrionWorkflowState {
	return {
		domain: 'admin_home',
		step: 'collecting',
		returnToFinalReview: false,
		summary: null,
		proposal: null,
		draftSummary: null,
		draftProposal: null,
	};
}

export function createWorkflowForDomain(domain: OrionWorkflowDomain): OrionWorkflowState {
	return {
		domain,
		step: 'collecting',
		activeCardKey:
			domain === 'site_profile'
				? SITE_PROFILE_SITE_TYPE_CARD_KEY
				: domain === 'site_config'
					? SITE_CONFIG_BRANDING_CARD_KEY
					: null,
		returnToFinalReview: false,
		summary: null,
		proposal: null,
		draftSummary: null,
		draftProposal: null,
	};
}

export function workflowDomainForPath(pathname: string): OrionWorkflowDomain {
	if (pathname === '/admin' || pathname === '/admin/') return 'admin_home';
	if (pathname.startsWith('/admin/site-profile')) return 'site_profile';
	if (pathname.startsWith('/admin/site')) return 'site_config';
	if (/^\/admin\/pages\/\d+\/?$/.test(pathname)) return 'contact_page';
	return 'site_profile';
}
