import type { OrionLabels, OrionPageContext, OrionWorkflowDomain } from '../../core/types';

export function contextForDomain(
	domain: OrionWorkflowDomain,
	baseContext: OrionPageContext,
	labels: OrionLabels,
): OrionPageContext {
	if (domain === 'site_config') {
		return {
			key: 'site_config',
			step: labels.siteConfigStep,
			title: labels.siteConfigTitle,
			goal: labels.siteConfigGoal,
			prompt: labels.siteConfigPrompt,
			allowedActions: [],
		};
	}
	if (domain === 'contact_page') {
		return {
			key: 'pages',
			step: labels.pagesStep,
			title: labels.pagesTitle,
			goal: labels.pagesGoal,
			prompt: labels.pagesPrompt,
			allowedActions: [],
		};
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
