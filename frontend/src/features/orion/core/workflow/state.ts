import type { OrionWorkflowDomain, OrionWorkflowState } from '../types';

export function defaultWorkflowState(): OrionWorkflowState {
	return {
		domain: 'admin_home',
		step: 'collecting',
		summary: null,
		proposal: null,
	};
}

export function createWorkflowForDomain(domain: OrionWorkflowDomain): OrionWorkflowState {
	return {
		domain,
		step: 'collecting',
		summary: null,
		proposal: null,
	};
}

export function workflowDomainForPath(pathname: string): OrionWorkflowDomain {
	if (pathname === '/admin' || pathname === '/admin/') return 'admin_home';
	if (pathname.startsWith('/admin/site-profile')) return 'site_profile';
	if (pathname.startsWith('/admin/site')) return 'site_config';
	if (/^\/admin\/pages\/\d+\/?$/.test(pathname)) return 'contact_page';
	return 'site_profile';
}
