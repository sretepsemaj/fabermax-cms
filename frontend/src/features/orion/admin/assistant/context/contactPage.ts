import type { OrionLabels, OrionPageContext } from '../../../core/types';
import { getAdminPage } from '../../../../pages/admin/api';
import type { OrionPageContextSeed } from './pageContext';

export const contactPageContext: OrionPageContextSeed = {
	key: 'pages',
	stepKey: 'admin.orion.pages.step',
	stepFallback: 'Step 04',
	titleKey: 'admin.orion.pages.title',
	titleFallback: 'Pages',
	goalKey: 'admin.orion.pages.goal',
	goalFallback: 'Help plan and edit pages using the existing CMS page templates.',
	promptKey: 'admin.orion.pages.prompt',
	promptFallback:
		'Tell me what this page or section should communicate. I can help turn that into page content using the existing templates.',
	allowedActions: ['collect_context', 'summarize_context', 'propose_page_update'],
};

function isRecord(value: unknown): value is Record<string, unknown> {
	return Boolean(value && typeof value === 'object' && !Array.isArray(value));
}

export function readPageIdFromPathname(pathname: string): number | null {
	const match = pathname.match(/^\/admin\/pages\/(\d+)\/?$/);
	if (!match) return null;
	const pageId = Number(match[1]);
	return Number.isFinite(pageId) && pageId > 0 ? pageId : null;
}

export async function loadContactPageContext(
	pathname: string,
): Promise<{ pageId: number | null; currentContent: Record<string, unknown> | null }> {
	const pageId = readPageIdFromPathname(pathname);
	if (!pageId) return { pageId: null, currentContent: null };
	const page = await getAdminPage(pageId);
	if (page.template !== 'contact') {
		throw new Error('Orion contact flow can only run on contact template pages.');
	}
	return {
		pageId,
		currentContent: isRecord(page.content) ? page.content : {},
	};
}

export function contactPageContextForLabels(labels: OrionLabels): OrionPageContext {
	return {
		key: 'pages',
		step: labels.pagesStep,
		title: labels.pagesTitle,
		goal: labels.pagesGoal,
		prompt: labels.pagesPrompt,
		allowedActions: [],
	};
}
