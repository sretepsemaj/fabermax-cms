import type { OrionPageContext, OrionWorkflowDomain } from '../../../../core/types';
import type { OrionSiteConfigLabels } from '../../siteConfig/context/labels';
import type { OrionPageContextSeed } from '../types/pageContext';
import { siteConfigContextForLabels, siteConfigPageContext } from '../../siteConfig/context/pageContext';
import { siteProfilePageContext } from '../../siteProfile/context/pageContext';

const adminHomePageContext: OrionPageContextSeed = {
	key: 'admin_home',
	stepKey: 'admin.orion.admin_home.step',
	stepFallback: '',
	titleKey: 'admin.orion.admin_home.title',
	titleFallback: 'Admin Home',
	goalKey: 'admin.orion.admin_home.goal',
	goalFallback: 'Explain the setup path and help the admin start the first step.',
	promptKey: 'admin.orion.admin_home.prompt',
	promptFallback:
		'Welcome! I’m Orion. I can help you set up this website step by step.\n\nThis admin home page shows the main steps we’ll work through to get the site ready. I can answer questions about any step, or we can get started now.',
	allowedActions: ['answer_setup_questions', 'route_to_site_profile'],
};

export const assistantFallbackPageContext: OrionPageContext = {
	key: adminHomePageContext.key,
	step: adminHomePageContext.stepFallback,
	title: adminHomePageContext.titleFallback,
	goal: adminHomePageContext.goalFallback,
	prompt: adminHomePageContext.promptFallback,
	allowedActions: adminHomePageContext.allowedActions,
};

export function getAssistantPageContext(pathname: string): OrionPageContextSeed {
	if (pathname === '/admin' || pathname === '/admin/') return adminHomePageContext;
	if (pathname.startsWith('/admin/site-profile')) return siteProfilePageContext;
	if (pathname.startsWith('/admin/site')) return siteConfigPageContext;
	return adminHomePageContext;
}

export function getVisiblePageContext(
	domain: OrionWorkflowDomain,
	baseContext: OrionPageContext,
	labels: OrionSiteConfigLabels,
): OrionPageContext {
	if (domain === 'site_config') {
		return siteConfigContextForLabels(labels);
	}
	return baseContext;
}

export function applyVisibleContext(root: HTMLElement, context: OrionPageContext): void {
	const stepEl = root.querySelector<HTMLElement>('[data-orion-step]');
	const titleEl = root.querySelector<HTMLElement>('[data-orion-title]');
	const goalEl = root.querySelector<HTMLElement>('[data-orion-goal]');
	if (stepEl) stepEl.textContent = context.step;
	if (titleEl) titleEl.textContent = context.title;
	if (goalEl) goalEl.textContent = context.goal;
}
