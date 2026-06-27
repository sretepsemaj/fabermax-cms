import type { APIRoute } from 'astro';

import { updateAdminLanguage } from '../../../../features/i18n/admin/api';
import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';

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
	const adminLocale = String(form.get('admin_locale') || '').trim().toLowerCase();
	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const headers = { cookie: request.headers.get('cookie') ?? '' };

	try {
		await updateAdminLanguage(adminLocale, { apiBaseUrl, headers });
		return redirect(redirectWithMessageKey('/admin', 'admin.index.actions.language.saved'), 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: '';
		return redirect(
			message
				? redirectWithErrorText('/admin', message)
				: redirectWithErrorKey('/admin', 'admin.index.actions.language.save_failed'),
			303,
		);
	}
};
