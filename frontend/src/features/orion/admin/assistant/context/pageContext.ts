import type { OrionLabels, OrionPageContext, OrionWorkflowDomain } from '../../../core/types';
import { contactPageContext, contactPageContextForLabels } from './contactPage';
import { headerNavPageContext } from './headerNav';
import { siteConfigContextForLabels, siteConfigPageContext } from './siteConfig';
import { siteProfilePageContext } from './siteProfile';

export type OrionPageContextSeed = {
	key: string;
	stepKey: string;
	stepFallback: string;
	titleKey: string;
	titleFallback: string;
	goalKey: string;
	goalFallback: string;
	promptKey: string;
	promptFallback: string;
	allowedActions: string[];
};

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

const footerPageContext: OrionPageContextSeed = {
	key: 'footer',
	stepKey: 'admin.orion.footer.step',
	stepFallback: 'Step 05',
	titleKey: 'admin.orion.footer.title',
	titleFallback: 'Footer',
	goalKey: 'admin.orion.footer.goal',
	goalFallback: 'Help configure footer content, links, social links, and copyright.',
	promptKey: 'admin.orion.footer.prompt',
	promptFallback:
		'Tell me what should appear at the bottom of the site. I can help with a tagline, useful links, social links, and copyright text.',
	allowedActions: ['collect_context', 'summarize_context', 'propose_footer_update'],
};

const mediaPageContext: OrionPageContextSeed = {
	key: 'media',
	stepKey: 'admin.orion.media.step',
	stepFallback: 'Step 06',
	titleKey: 'admin.orion.media.title',
	titleFallback: 'Media',
	goalKey: 'admin.orion.media.goal',
	goalFallback: 'Help organize media using the existing media vocabulary.',
	promptKey: 'admin.orion.media.prompt',
	promptFallback:
		'Tell me what kind of images or files you are adding. I can help keep them organized for pages and galleries.',
	allowedActions: ['collect_context', 'summarize_context', 'propose_media_labels'],
};

export function getAssistantPageContext(pathname: string): OrionPageContextSeed {
	if (pathname === '/admin' || pathname === '/admin/') return adminHomePageContext;
	if (pathname.startsWith('/admin/site-profile')) return siteProfilePageContext;
	if (pathname.startsWith('/admin/site')) return siteConfigPageContext;
	if (pathname.startsWith('/admin/pages')) return contactPageContext;
	if (pathname.startsWith('/admin/headerNav')) return headerNavPageContext;
	if (pathname.startsWith('/admin/footer')) return footerPageContext;
	if (pathname.startsWith('/admin/media')) return mediaPageContext;
	return adminHomePageContext;
}

export function contextForDomain(
	domain: OrionWorkflowDomain,
	baseContext: OrionPageContext,
	labels: OrionLabels,
): OrionPageContext {
	if (domain === 'site_config') {
		return siteConfigContextForLabels(labels);
	}
	if (domain === 'contact_page') {
		return contactPageContextForLabels(labels);
	}
	return baseContext;
}

export function updateVisibleContext(root: HTMLElement, context: OrionPageContext): void {
	const stepEl = root.querySelector<HTMLElement>('[data-orion-step]');
	const titleEl = root.querySelector<HTMLElement>('[data-orion-title]');
	const goalEl = root.querySelector<HTMLElement>('[data-orion-goal]');
	if (stepEl) stepEl.textContent = context.step;
	if (titleEl) titleEl.textContent = context.title;
	if (goalEl) goalEl.textContent = context.goal;
}
