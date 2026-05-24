import { getAdminPage } from '../../../pages/admin/api';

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
