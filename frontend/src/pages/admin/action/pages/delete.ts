import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { deleteAdminPage } from '../../../../features/pages/admin/api';

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const id = Number(String(form.get('existingId') || form.get('id') || '').trim());
	if (!Number.isFinite(id) || id <= 0) return redirect(redirectWithErrorKey('/admin/pages', 'admin.actions.pages.delete.select_page'), 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);

	try {
		await deleteAdminPage(id, {
			apiBaseUrl,
			headers: { cookie: request.headers.get('cookie') ?? '' },
		});
	} catch {
		return redirect(redirectWithErrorKey('/admin/pages', 'admin.actions.pages.delete.failed'), 303);
	}

	return redirect(redirectWithMessageKey('/admin/pages', 'admin.actions.pages.delete.deleted'), 303);
};
