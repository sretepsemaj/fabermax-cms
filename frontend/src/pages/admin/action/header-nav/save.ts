import type { APIRoute } from 'astro';

import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';
import { redirectWithErrorKey, redirectWithErrorText, redirectWithMessageKey } from '../../../../lib/admin/actionMessages';
import { updateAdminHeaderNavSettings } from '../../../../features/headerNav/admin/api';
import { parseHeaderNavSettingsForm } from '../../../../features/headerNav/admin/forms/headerNavForm';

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
	const target = '/admin/headerNav';
	const form = await request.formData();

	try {
		const payload = parseHeaderNavSettingsForm(form);

		const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
		await updateAdminHeaderNavSettings(payload, {
			apiBaseUrl,
			headers: {
				cookie: request.headers.get('cookie') ?? '',
			},
		});

		return redirect(`${redirectWithMessageKey(target, 'admin.header_nav.actions.saved')}&orion_header_nav_saved=1`, 303);
	} catch (error) {
		const message = error instanceof Error && error.message.trim()
			? error.message.trim()
			: '';
		return redirect(
			message
				? redirectWithErrorText(target, message)
				: redirectWithErrorKey(target, 'admin.header_nav.actions.save_failed'),
			303,
		);
	}
};
