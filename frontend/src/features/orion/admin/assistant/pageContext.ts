import type { OrionPageContext } from '../../core/types';

type OrionPageContextSeed = {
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

const contexts: OrionPageContextSeed[] = [
	{
		key: 'admin_home',
		stepKey: 'admin.orion.admin_home.step',
		stepFallback: '',
		titleKey: 'admin.orion.admin_home.title',
		titleFallback: 'Admin Home',
		goalKey: 'admin.orion.admin_home.goal',
		goalFallback: 'Explain the setup path and help the admin start the first step.',
		promptKey: 'admin.orion.admin_home.prompt',
		promptFallback: 'Welcome! I’m Orion. I can help you set up this website step by step.\n\nThis admin home page shows the main steps we’ll work through to get the site ready. I can answer questions about any step, or we can get started now.',
		allowedActions: ['answer_setup_questions', 'route_to_site_profile'],
	},
	{
		key: 'site_profile',
		stepKey: 'admin.orion.site_profile.step',
		stepFallback: 'Step 01',
		titleKey: 'admin.orion.site_profile.title',
		titleFallback: 'Site Profile',
		goalKey: 'admin.orion.site_profile.goal',
		goalFallback: 'Understand what kind of site we are building before any setup work begins.',
		promptKey: 'admin.orion.site_profile.prompt',
		promptFallback: 'First, I’ll help choose the website structure.\n\nI need three things:\n1. What kind of work, business, or project this site is for\n2. What starter pages the site should begin with\n3. How your media or images, files, and content should be organized\n\nBasically, what do you do, and what kind of website are we making?',
		allowedActions: ['collect_context', 'summarize_context', 'propose_site_profile_update'],
	},
	{
		key: 'site_config',
		stepKey: 'admin.orion.site_config.step',
		stepFallback: 'Step 02',
		titleKey: 'admin.orion.site_config.title',
		titleFallback: 'Site Identity & Theme',
		goalKey: 'admin.orion.site_config.goal',
		goalFallback: 'Start with the site name, optional logo, and brand-name font.',
		promptKey: 'admin.orion.site_config.prompt',
		promptFallback: 'This page controls your site name, logo, and color theme for the entire site.\n\nFor the first section, give me:\n1. Your site name\n2. Whether you already have a logo file path\n3. Whether you want a special font just for the site name\n\nIf you do not have a logo or special brand font yet, you can leave those blank. The next sections will handle the main site font, colors, and theme.',
		allowedActions: ['collect_context', 'summarize_context', 'propose_site_config_update'],
	},
	{
		key: 'pages',
		stepKey: 'admin.orion.pages.step',
		stepFallback: 'Step 03',
		titleKey: 'admin.orion.pages.title',
		titleFallback: 'Pages',
		goalKey: 'admin.orion.pages.goal',
		goalFallback: 'Help plan and edit pages using the existing CMS page templates.',
		promptKey: 'admin.orion.pages.prompt',
		promptFallback: 'Tell me what this page or section should communicate. I can help turn that into page content using the existing templates.',
		allowedActions: ['collect_context', 'summarize_context', 'propose_page_update'],
	},
	{
		key: 'header_nav',
		stepKey: 'admin.orion.header_nav.step',
		stepFallback: 'Step 04',
		titleKey: 'admin.orion.header_nav.title',
		titleFallback: 'Header Navigation',
		goalKey: 'admin.orion.header_nav.goal',
		goalFallback: 'Help configure navigation and header layout using existing settings.',
		promptKey: 'admin.orion.header_nav.prompt',
		promptFallback: 'Tell me how you want visitors to move through the site. I can help with labels, visible links, and the header style.',
		allowedActions: ['collect_context', 'summarize_context', 'propose_header_nav_update'],
	},
	{
		key: 'footer',
		stepKey: 'admin.orion.footer.step',
		stepFallback: 'Step 05',
		titleKey: 'admin.orion.footer.title',
		titleFallback: 'Footer',
		goalKey: 'admin.orion.footer.goal',
		goalFallback: 'Help configure footer content, links, social links, and copyright.',
		promptKey: 'admin.orion.footer.prompt',
		promptFallback: 'Tell me what should appear at the bottom of the site. I can help with a tagline, useful links, social links, and copyright text.',
		allowedActions: ['collect_context', 'summarize_context', 'propose_footer_update'],
	},
	{
		key: 'media',
		stepKey: 'admin.orion.media.step',
		stepFallback: 'Step 06',
		titleKey: 'admin.orion.media.title',
		titleFallback: 'Media',
		goalKey: 'admin.orion.media.goal',
		goalFallback: 'Help organize media using the existing media vocabulary.',
		promptKey: 'admin.orion.media.prompt',
		promptFallback: 'Tell me what kind of images or files you are adding. I can help keep them organized for pages and galleries.',
		allowedActions: ['collect_context', 'summarize_context', 'propose_media_labels'],
	},
];

export function getAssistantPageContext(pathname: string): OrionPageContextSeed {
	if (pathname === '/admin' || pathname === '/admin/') return contexts[0];
	if (pathname.startsWith('/admin/site-profile')) return contexts[1];
	if (pathname.startsWith('/admin/site')) return contexts[2];
	if (pathname.startsWith('/admin/pages')) return contexts[3];
	if (pathname.startsWith('/admin/headerNav')) return contexts[4];
	if (pathname.startsWith('/admin/footer')) return contexts[5];
	if (pathname.startsWith('/admin/media')) return contexts[6];
	return contexts[0];
}
