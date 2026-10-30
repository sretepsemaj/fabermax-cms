import type { OrionPageContext } from '../../../../core/types';
import type { OrionPageContextSeed } from '../../shared/types/pageContext';

export const adminHomePageContext: OrionPageContextSeed = {
	key: 'admin_home',
	stepKey: 'admin.orion.admin_home.step',
	stepFallback: '',
	titleKey: 'admin.orion.admin_home.title',
	titleFallback: 'Help',
	goalKey: 'admin.orion.admin_home.goal',
	goalFallback: 'Answer questions about the admin and point the way.',
	promptKey: 'admin.orion.admin_home.prompt',
	promptFallback:
		'Hi! This is Help. Ask me how to do anything in the admin, or where to find it, and I’ll point the way.\n\nNew here? The setup steps on the admin home page are the place to begin.',
	allowedActions: ['answer_setup_questions', 'route_to_site_profile'],
};

export const adminHomeFallbackPageContext: OrionPageContext = {
	key: adminHomePageContext.key,
	step: adminHomePageContext.stepFallback,
	title: adminHomePageContext.titleFallback,
	goal: adminHomePageContext.goalFallback,
	prompt: adminHomePageContext.promptFallback,
	allowedActions: adminHomePageContext.allowedActions,
};
