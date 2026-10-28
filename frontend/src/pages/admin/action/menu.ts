import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../lib/admin/actionMessages';
import { changeAdminMenu } from '../../../features/menu/admin/api';
import { pageErrorMessage } from '../../../features/pages/admin/errors';

const BACK = '/admin/pages';
// Back to the Menu card, after the notice (a #fragment must come last).
const toMenu = (location: string) => `${location}#menu`;

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

type MenuRequest = { route: string; body: Record<string, unknown> } | { error: string };

/**
 * The Menu card is one form; the button pressed says what to do, as
 * "<operation>:<page id>" (move-up:12, rename:12, ungroup:12...).
 */
function menuRequest(form: FormData): MenuRequest {
	const [operation, rawId] = String(form.get('op') || '').split(':');
	const pageId = Number(rawId);
	switch (operation) {
		case 'group': {
			const pageIds = form.getAll('page_ids').map(Number).filter((id) => Number.isInteger(id) && id > 0);
			const label = String(form.get('group_label') || '').trim();
			if (pageIds.length === 0) return { error: 'admin.actions.menu.select_pages' };
			if (!label) return { error: 'admin.actions.menu.label_required' };
			return { route: 'group', body: { page_ids: pageIds, label } };
		}
		case 'move-up':
		case 'move-down':
			return { route: 'move', body: { page_id: pageId, direction: operation === 'move-up' ? 'up' : 'down' } };
		case 'out':
			return { route: 'parent', body: { page_id: pageId, parent_id: null } };
		case 'hide':
		case 'show':
			return { route: 'visibility', body: { page_id: pageId, in_menu: operation === 'show' } };
		case 'ungroup':
		case 'ungroup-hide':
			return { route: 'ungroup', body: { page_id: pageId, hide_group_page: operation === 'ungroup-hide' } };
		case 'rename': {
			const label = String(form.get(`label_${pageId}`) || '').trim();
			if (!label) return { error: 'admin.actions.menu.label_required' };
			return { route: 'rename', body: { page_id: pageId, label } };
		}
		case 'undo':
			return { route: 'undo', body: {} };
		default:
			return { error: 'admin.actions.menu.failed' };
	}
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const request_ = menuRequest(await request.formData());
	if ('error' in request_) return redirect(toMenu(redirectWithErrorKey(BACK, request_.error)), 303);

	try {
		await changeAdminMenu(request_.route, request_.body, {
			apiBaseUrl: resolveSsrApiBaseUrl(url.origin),
			headers: { cookie: request.headers.get('cookie') ?? '' },
		});
	} catch (error) {
		const message = pageErrorMessage(error);
		return redirect(toMenu(message ? redirectWithErrorText(BACK, message) : redirectWithErrorKey(BACK, 'admin.actions.menu.failed')), 303);
	}

	return redirect(toMenu(redirectWithMessageKey(BACK, request_.route === 'undo' ? 'admin.actions.menu.undone' : 'admin.actions.menu.saved')), 303);
};
