import type { OrionPageContextSeed } from './pageContext';

export const headerNavPageContext: OrionPageContextSeed = {
	key: 'header_nav',
	stepKey: 'admin.orion.header_nav.step',
	stepFallback: 'Step 03',
	titleKey: 'admin.orion.header_nav.title',
	titleFallback: 'Header & Navigation',
	goalKey: 'admin.orion.header_nav.goal',
	goalFallback: 'Help configure navigation and header layout using existing settings.',
	promptKey: 'admin.orion.header_nav.prompt',
	promptFallback:
		'Tell me how you want visitors to move through the site. I can help with labels, visible links, and the header style.',
	allowedActions: ['collect_context', 'summarize_context', 'propose_header_nav_update'],
};
